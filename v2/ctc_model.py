import pickle
from typing import List

import numpy as np
import tensorflow as tf
import torchaudio
from tensorflow.keras.layers import *
from torch import from_numpy, nn

phoneme_symbols = ['a', 'aa', 'b', 'd', 'dZ', 'e', 'e0', 'f', 'g', 'h', 'i', 'i0', 'ii', 'j', 'k', 'l', 'm', 'n', 'o', 'o0', 'p', 'r', 's', 'sh', 't', 'tS', 'tz', 'u', 'v', 'z', 'Z', 'sil']
phoneme_index = {phoneme: i+1 for i, phoneme in enumerate(phoneme_symbols)}
    

def build_model(num_features, num_tokens, cell_size=32, hidden_size=128) -> tf.keras.Model:
    encoder_inputs = Input(shape=(None, num_features))
    input_length = tf.reduce_max(tf.range(1, tf.shape(encoder_inputs)[1] + 1) * tf.cast(tf.reduce_any(encoder_inputs != 0, axis=-1), dtype=tf.int32), axis=-1)
    residual = Conv2D(32, 5, strides=2, padding="same", use_bias=False, activation="gelu")(tf.expand_dims(encoder_inputs, axis=-1))
    x = Conv2D(32, 5, padding="same", activation="gelu")(residual)
    cnn = x + residual
    # cnn = Conv1D(cell_size, 4, strides=2, padding="same", use_bias=False, activation="relu")(cnn)
    flattened_cnn = Reshape([-1, cnn.shape[-2] * cnn.shape[-1]])(cnn)
    flattened_cnn = LayerNormalization()(flattened_cnn)
    max_len = tf.reduce_max(input_length) / 2
    mask = tf.sequence_mask(tf.minimum((input_length + 3) / 2, max_len), max_len)
    masked_cnn = Masking()(flattened_cnn * tf.expand_dims(tf.cast(mask, tf.float32), axis=-1))
    encoder = Bidirectional(GRU(cell_size, return_sequences=True))(masked_cnn)
    hidden = TimeDistributed(Dense(hidden_size, activation="gelu"))(encoder)
    output = TimeDistributed(Dense(num_tokens))(hidden)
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
    loss = tf.nn.ctc_loss(y_true, y_pred, logits_length, label_length, logits_time_major=False)
    return tf.reduce_mean(loss)

def train():
    with open("dataset/features.pkl", "rb") as f:
        dataset = pickle.load(f)
    encoder_steps = 64
    num_features = 128
    decoder_steps = 32
    batch_size = 32
    num_test = 10000
    dataset = [
        entry 
        for entry in dataset 
        if entry["mel_spectrogram"].shape[-1] <= encoder_steps and len(entry["phonemes"][1:-1]) <= decoder_steps
    ]
    print(len(dataset))
    x = [entry["mel_spectrogram"] for entry in dataset]
    y = [
        [phoneme_index[phoneme] for phoneme in entry["phonemes"][1:-1]] 
        for entry in dataset
    ]
    train_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[num_test:], y[num_test:], noise=False),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), 
             tf.TensorSpec(shape=(None,), dtype=tf.int32))))
    train_dataset = train_dataset.shuffle(10000).padded_batch(batch_size)
    test_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[:num_test], y[:num_test]),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), 
             tf.TensorSpec(shape=(None,), dtype=tf.int32))))
    test_dataset = test_dataset.padded_batch(batch_size)

    model = build_model(num_features, len(phoneme_symbols) + 1, cell_size=64)
    # model.summary()
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3), loss=ctc_loss)

    model_checkpoint = tf.keras.callbacks.ModelCheckpoint(
        "models/ctc.{epoch:02d}-{val_loss:.2f}", monitor='val_loss', verbose=0, save_best_only=True,
        save_weights_only=True, mode='auto', save_freq='epoch')
    model.fit(x=train_dataset, epochs=100, validation_data=test_dataset, verbose=2, callbacks=[model_checkpoint])

def predict(model: tf.keras.Model, spectrogram: np.ndarray) -> str:
    logits = model(np.expand_dims(spectrogram, axis=0))
    logits = tf.transpose(logits, [1, 0, 2])
    decoded, probs = tf.nn.ctc_beam_search_decoder(logits, [logits.shape[0]], top_paths=5)
    print([pred.values for pred in decoded])
    print(probs)
    # probs = tf.nn.softmax(logits, axis=-1).numpy()
    # print(probs)
    # phonemes = np.argmax(probs, axis=-1)
    # print(phonemes)
    # print(" ".join([phoneme_symbols[phoneme - 1] if phoneme > 0 else "_" for phoneme in phonemes[0]]))
    
if __name__ == "__main__":
    train()
    # with open("/Users/stefan/Nextcloud/Projects/Pronounce/features.pkl", "rb") as f:
    #     dataset = pickle.load(f)

    # model = build_model(128, len(phoneme_symbols) + 1, cell_size=64)
    # model.load_weights("models/ctc.03-516.18")
    # x = dataset[0]["mel_spectrogram"].squeeze().transpose()
    # logits = model(np.expand_dims(x, axis=0))
    # y = np.array([[0] + [phoneme_index[phoneme] for phoneme in dataset[0]["phonemes"][1:-1]] + [0]]) 
    # print(ctc_loss(y, logits))