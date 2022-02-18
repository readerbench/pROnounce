import pickle
from typing import List

import numpy as np
import tensorflow as tf
import torchaudio
from tensorflow.keras.layers import *
from torch import from_numpy, nn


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
    encoder = Bidirectional(GRU(cell_size, return_sequences=True))(masked_inputs)
    hidden = TimeDistributed(Dense(hidden_size, activation="relu"))(encoder)
    output = TimeDistributed(Dense(num_tokens, activation="softmax"))(hidden)
    model = tf.keras.Model(encoder_inputs, output)
    return model

def dataset_generator(all_x: np.ndarray, all_y: np.ndarray, noise=False):
    def generator():
        noise_generator = nn.Sequential(
            torchaudio.transforms.FrequencyMasking(freq_mask_param=15),
            torchaudio.transforms.TimeMasking(time_mask_param=3)
        )
        for x, y in zip(all_x, all_y):
            if noise:
                yield noise_generator(from_numpy(x)).numpy().squeeze().transpose(), y
            else:
                yield x.squeeze().transpose(), y
    return generator

def ctc_loss(y_true, y_pred):
    label_length = tf.squeeze(tf.math.count_nonzero(y_true, axis=-1, keepdims=True), axis=-1)
    logits_length = tf.reduce_sum(tf.cast(y_pred._keras_mask,tf.int32), axis=1)
    print(y_true.shape, y_pred.shape, logits_length.shape, label_length.shape)
    loss = tf.nn.ctc_loss(y_true, y_pred, logits_length, label_length, logits_time_major=False)
    return tf.reduce_mean(loss)

def train():
    with open("dataset/features.pkl", "rb") as f:
        dataset = pickle.load(f)
    phoneme_symbols = ['a', 'aa', 'b', 'd', 'dZ', 'e', 'e0', 'f', 'g', 'h', 'i', 'i0', 'ii', 'j', 'k', 'l', 'm', 'n', 'o', 'o0', 'p', 'r', 's', 'sh', 't', 'tS', 'tz', 'u', 'v', 'z', 'Z', 'sil']
    phoneme_index = {phoneme: i+1 for i, phoneme in enumerate(phoneme_symbols)}
    encoder_steps = 128
    num_features = 128
    decoder_steps = 32
    batch_size = 64
    dataset = [
        entry 
        for entry in dataset 
        if entry["mel_spectrogram"].shape[-1] <= encoder_steps and len(entry["phonemes"]) <= decoder_steps
    ]
    print(len(dataset))
    x = [entry["mel_spectrogram"] for entry in dataset]
    y = [
        [phoneme_index[phoneme] for phoneme in entry["phonemes"][1:-1]] 
        for entry in dataset
    ]
    train_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[10000:], y[10000:], noise=True),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), 
             tf.TensorSpec(shape=(None,), dtype=tf.int32))))
    train_dataset = train_dataset.shuffle(10000).padded_batch(batch_size)
    test_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[:10000], y[:10000]),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), 
             tf.TensorSpec(shape=(None,), dtype=tf.int32))))
    test_dataset = test_dataset.padded_batch(batch_size)

    model = build_model(num_features, len(phoneme_symbols) + 1, cell_size=128)
    # model.summary()
    model.compile(optimizer='adam', loss=ctc_loss)

    model_checkpoint = tf.keras.callbacks.ModelCheckpoint(
        "models/weights.{epoch:02d}-{val_loss:.2f}", monitor='val_loss', verbose=0, save_best_only=True,
        save_weights_only=True, mode='auto', save_freq='epoch')
    model.fit(x=train_dataset, epochs=10, validation_data=test_dataset, verbose=2, callbacks=[model_checkpoint])

if __name__ == "__main__":
    train()
