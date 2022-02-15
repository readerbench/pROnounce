import pickle
from typing import List

import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import (LSTM, Bidirectional, Dense, Embedding,
                                     Input, LSTMCell, Masking, Attention, Concatenate, TimeDistributed, Conv1D)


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

def build_model(num_features, num_tokens, cell_size=32, hidden_size=128):
    encoder_inputs = Input(shape=(None, num_features))
    cnn = Conv1D(cell_size // 2, 4, strides=2, padding="same", use_bias=False, activation="relu")(encoder_inputs)
    cnn = Conv1D(cell_size, 4, strides=2, padding="same", use_bias=False, activation="relu")(cnn)
    masked_inputs = Masking()(cnn)
    encoder = LSTM(cell_size, return_sequences=True, return_state=True)
    encoder_outputs, enc_h, enc_c = encoder(masked_inputs)

    decoder_inputs = Input(shape=(None,), dtype=tf.int32)
    decoder_embedding = Embedding(input_dim=num_tokens, output_dim=128, mask_zero=True)(decoder_inputs)
    decoder_outputs = LSTM(cell_size, return_sequences=True)(decoder_embedding, initial_state=[enc_h, enc_c])
    keys = TimeDistributed(Dense(cell_size))(encoder_outputs)
    values = TimeDistributed(Dense(cell_size))(encoder_outputs)
    context = Attention(use_scale=True)([decoder_outputs, values, keys])
    concat = Concatenate(axis=-1)([decoder_outputs, context])
    hidden = TimeDistributed(Dense(hidden_size, activation="relu"))(concat)
    output = TimeDistributed(Dense(num_tokens, activation="softmax"))(hidden)
    model = tf.keras.Model([encoder_inputs, decoder_inputs], output)
    return model

def dataset_generator(all_x: np.ndarray, all_y: np.ndarray, noise=False):
    def generator():
        for x, y in zip(all_x, all_y):
            yield ((x, y[:-1]), y[1:])
            if noise:
                for i in range(5):
                    error = np.random.normal(scale=0.1) * np.array(x != 0, dtype=np.float32)
                    yield ((x + error , y[:-1]), y[1:])
                # for i in range(4, 9, 4):
                #     yield ((np.concatenate([x[i:], np.zeros_like(x[:i])], axis=0), y[:-1]), y[1:])
                #     yield ((np.concatenate([np.zeros_like(x[:i]), x[:-i]], axis=0), y[:-1]), y[1:])
    return generator



def train():
    with open("dataset/features.pkl", "rb") as f:
        dataset = pickle.load(f)
    phoneme_symbols = ['<ro_RO>', '<end>', 'a', 'aa', 'b', 'd', 'dZ', 'e', 'e0', 'f', 'g', 'h', 'i', 'i0', 'ii', 'j', 'k', 'l', 'm', 'n', 'o', 'o0', 'p', 'r', 's', 'sh', 't', 'tS', 'tz', 'u', 'v', 'z', 'Z', 'sil']
    phoneme_index = {phoneme: i+1 for i, phoneme in enumerate(phoneme_symbols)}
    encoder_steps = 128
    decoder_steps = 32
    batch_size = 64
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
        dataset_generator(x[10000:], y[10000:], noise=True),
        output_signature=(
            (tf.TensorSpec(shape=(encoder_steps, 128), dtype=tf.float32), tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)))
    train_dataset = train_dataset.shuffle(10000).batch(batch_size)
    test_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[:10000], y[:10000]),
        output_signature=(
            (tf.TensorSpec(shape=(encoder_steps, 128), dtype=tf.float32), tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(decoder_steps-1,), dtype=tf.int32)))
    test_dataset = test_dataset.batch(batch_size)

    model = build_model(x[0].shape[-1], len(phoneme_symbols) + 1, cell_size=128)
    # model.summary()
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=["accuracy"])

    model_checkpoint = tf.keras.callbacks.ModelCheckpoint(
        "models/weights.{epoch:02d}-{val_loss:.2f}", monitor='val_loss', verbose=0, save_best_only=True,
        save_weights_only=True, mode='auto', save_freq='epoch')
    model.fit(x=train_dataset, epochs=50, validation_data=test_dataset, verbose=2, callbacks=[model_checkpoint])

if __name__ == "__main__":
    train()
