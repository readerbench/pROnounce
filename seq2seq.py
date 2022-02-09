import pickle
from typing import List

import numpy as np
import tensorflow as tf
from dp.model.model import load_checkpoint
from tensorflow.keras.layers import (LSTM, Bidirectional, Dense, Embedding,
                                     Input, LSTMCell, Masking, Attention, Concatenate, TimeDistributed)

from text_transform import TextTransform


def pad(features: List[np.ndarray], maxsize=128) -> np.ndarray:
    result = [
        entry.reshape((1, -1, 128))[:, :maxsize, :]
        for entry in features
    ]
    result = [
        np.concatenate([entry, np.zeros((1, maxsize-entry.shape[1], 128), dtype=np.float32)], axis=1)
        for entry in result
    ]
    # return result
    return np.concatenate(result, axis=0)

def build_model(num_features, num_tokens, cell_size=32):
    encoder_inputs = Input(shape=(None, num_features))
    masked_inputs = Masking()(encoder_inputs)
    encoder = LSTM(cell_size, return_sequences=True, return_state=True)
    encoder_outputs, enc_h, enc_c = encoder(masked_inputs)

    decoder_inputs = Input(shape=(None,), dtype=tf.int32)
    decoder_embedding = Embedding(input_dim=num_tokens, output_dim=16, mask_zero=True)(decoder_inputs)
    decoder_outputs = LSTM(cell_size, return_sequences=True)(decoder_embedding, initial_state=[enc_h, enc_c])
    queries = TimeDistributed(Dense(cell_size, use_bias=False))(decoder_outputs)
    decoder_mask = tf.not_equal(decoder_inputs, tf.zeros_like(decoder_inputs))
    print(decoder_mask)
    encoder_mask = tf.reduce_all(tf.not_equal(encoder_inputs, tf.zeros_like(encoder_inputs)), axis=-1)
    print(encoder_mask)
    context = Attention()(
        [queries, encoder_outputs],
        mask=[decoder_mask, encoder_mask])
    concat = Concatenate(axis=-1)([decoder_outputs, context])
    hidden = TimeDistributed(Dense(32, activation="relu"))(concat)
    output = TimeDistributed(Dense(num_tokens, activation="softmax"))(hidden)
    model = tf.keras.Model([encoder_inputs, decoder_inputs], output)
    return model

def dataset_generator(all_x: np.ndarray, all_y: np.ndarray):
    def generator():
        for x, y in zip(all_x, all_y):
            yield ((x, y[:-1]), y[1:])
    return generator

if __name__ == "__main__":
    with open("dataset/features.pkl", "rb") as f:
        dataset = pickle.load(f)
    phoneme_symbols = ['<ro_RO>', '<end>', 'a', 'aa', 'b', 'd', 'dZ', 'e', 'e0', 'f', 'g', 'h', 'i', 'i0', 'ii', 'j', 'k', 'l', 'm', 'n', 'o', 'o0', 'p', 'r', 's', 'sh', 't', 'tS', 'tz', 'u', 'v', 'z', 'Z', 'sil']
    phoneme_index = {phoneme: i+1 for i, phoneme in enumerate(phoneme_symbols)}
    encoder_steps = 128
    decoder_steps = 32
    dataset = [
        entry 
        for entry in dataset 
        if entry["mel_spectrogram"].shape[-1] <= encoder_steps and len(entry["phonemes"]) <= decoder_steps
    ]
    print(len(dataset))
    x = pad([entry["mel_spectrogram"] for entry in dataset])
    y = [
        [phoneme_index[phoneme] for phoneme in entry["phonemes"]] 
        for entry in dataset
    ]
    y = np.array([phonemes + [0] * (decoder_steps - len(phonemes)) for phonemes in y])
    train_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[10000:], y[10000:]),
        output_signature=(
            (tf.TensorSpec(shape=(encoder_steps, 128), dtype=tf.float32), tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)))
    train_dataset = train_dataset.shuffle(1000).batch(32)
    test_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[:10000], y[:10000]),
        output_signature=(
            (tf.TensorSpec(shape=(encoder_steps, 128), dtype=tf.float32), tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)))
    test_dataset = test_dataset.batch(32)

    model = build_model(x[0].shape[-1], len(phoneme_symbols) + 1, cell_size=32)
    model.summary()
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=["accuracy"])
    model.fit(
        x=train_dataset, epochs=20, validation_data=test_dataset)
