import pickle
from typing import List

import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import *
from torch import from_numpy, nn
import torchaudio

from audio_processor import AudioProcessor

phoneme_symbols = ['<ro_RO>', '<end>', 'a', 'aa', 'b', 'd', 'dZ', 'e', 'e0', 'f', 'g', 'h', 'i', 'i0', 'ii', 'j', 'k', 'l', 'm', 'n', 'o', 'o0', 'p', 'r', 's', 'sh', 't', 'tS', 'tz', 'u', 'v', 'z', 'Z', 'sil']
phoneme_index = {phoneme: i+1 for i, phoneme in enumerate(phoneme_symbols)}
    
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
    input_length = tf.reduce_max(tf.range(1, tf.shape(encoder_inputs)[1] + 1) * tf.cast(tf.reduce_any(encoder_inputs != 0, axis=-1), dtype=tf.int32), axis=-1)
    x = Conv2D(16, 5, strides=2, padding="same", use_bias=True, activation="gelu")(tf.expand_dims(encoder_inputs, axis=-1))
    x = Conv2D(16, 5, padding="same", strides=(1, 2), activation="gelu")(x)
    # residual = x + residual
    cnn = Conv2D(16, 5, padding="same", strides=(1, 2), activation="gelu")(x)
    # cnn = residual + x
    # flattened_cnn = tf.reduce_max(cnn, axis=2)
    flattened_cnn = Reshape([-1, cnn.shape[-2] * cnn.shape[-1]])(cnn)
    flattened_cnn = LayerNormalization()(flattened_cnn)
    len = (input_length + 3) // 2
    max_len = tf.cast(tf.math.ceil(tf.reduce_max(input_length) / 2), tf.int32)
    mask = tf.sequence_mask(tf.minimum(len, max_len), max_len)
    masked_cnn = Masking()(flattened_cnn * tf.expand_dims(tf.cast(mask, tf.float32), axis=-1))
    masked_cnn = Dropout(0.2)(masked_cnn)
    reduced_features = TimeDistributed(Dense(cell_size, activation="gelu"))(masked_cnn)
    encoder = Bidirectional(GRU(cell_size // 2, return_sequences=True))
    encoder_outputs = encoder(reduced_features)
    encoder_h = GlobalAveragePooling1D()(encoder_outputs)
    decoder_inputs = Input(shape=(None,), dtype=tf.int32)
    decoder_embedding = Embedding(input_dim=num_tokens, output_dim=128, mask_zero=True)(decoder_inputs)
    decoder_outputs = GRU(cell_size, return_sequences=True)(decoder_embedding, initial_state=encoder_h)
    keys = TimeDistributed(Dense(cell_size))(encoder_outputs)
    values = TimeDistributed(Dense(cell_size))(encoder_outputs)
    context = Attention(use_scale=True)([decoder_outputs, values, keys])
    concat = Concatenate(axis=-1)([decoder_outputs, context])
    hidden = TimeDistributed(Dense(hidden_size, activation="gelu"))(concat)
    output = TimeDistributed(Dense(num_tokens, activation="softmax"))(hidden)
    model = tf.keras.Model([encoder_inputs, decoder_inputs], output)
    return model

def dataset_generator(all_x: np.ndarray, all_y: np.ndarray, noise=False):
    def generator():
        noise_generator = nn.Sequential(
            torchaudio.transforms.FrequencyMasking(freq_mask_param=15),
            torchaudio.transforms.TimeMasking(time_mask_param=3)
        )
        for x, y in zip(all_x, all_y):
            if noise:
                yield ((noise_generator(from_numpy(x)).numpy().squeeze().transpose(), y[:-1]), y[1:])
            else:
                yield ((x.squeeze().transpose(), y[:-1]), y[1:])
    return generator



def train():
    # with open("/Users/stefan/Nextcloud/Projects/Pronounce/features.pkl", "rb") as f:
    with open("dataset/features.pkl", "rb") as f:
        dataset = pickle.load(f)
    encoder_steps = 128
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
        [phoneme_index[phoneme] for phoneme in entry["phonemes"]] 
        for entry in dataset
    ]
    train_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[10000:], y[10000:], noise=True),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), tf.TensorSpec(shape=(None,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(None,), dtype=tf.int32)))
    train_dataset = train_dataset.shuffle(10000).padded_batch(batch_size)
    test_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[:10000], y[:10000]),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), tf.TensorSpec(shape=(None,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(None,), dtype=tf.int32)))
    test_dataset = test_dataset.padded_batch(batch_size)

    model = build_model(128, len(phoneme_symbols) + 1, cell_size=128, hidden_size=64)
    # model.summary()
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=["accuracy"])

    model_checkpoint = tf.keras.callbacks.ModelCheckpoint(
        "models/seq2seq.{epoch:02d}-{val_loss:.2f}", monitor='val_loss', verbose=0, save_best_only=True,
        save_weights_only=True, mode='auto', save_freq='epoch')
    model.fit(x=train_dataset, epochs=100, validation_data=test_dataset, verbose=2, callbacks=[model_checkpoint])
    # for entry in train_dataset:
    #     model(entry[0])
    #     break

def predict(model: tf.keras.Model, spectrogram: np.ndarray, target: np.ndarray) -> float:
    spectrogram = np.expand_dims(spectrogram, axis=0)
    target = np.expand_dims(target, axis=0)
    logits = model([spectrogram, target[:, :-1]])
    for i, f in enumerate(target[0, 1:]):
        print(phoneme_symbols[f - 1], float(logits[0][i, f]))
        

if __name__ == "__main__":
    train()
    # with open("/Users/stefan/Nextcloud/Projects/Pronounce/features.pkl", "rb") as f:
    #     dataset = pickle.load(f)

    # model = build_model(128, len(phoneme_symbols) + 1, cell_size=128, hidden_size=64)
    # model.load_weights("models/seq2seq.98-0.05")
    # ap = AudioProcessor()
    # target = ["<ro_RO>", "f", "i", "g", "u", "r", "j", "i", "n", "aa", "<end>"]
    # target = np.array([phoneme_index[f] for f in target])
    # predict(model, ap("figurina-mod.wav"), target)
    # x = dataset[0]["mel_spectrogram"].squeeze().transpose()
    # print(dataset[0]["phonemes"])
    # predict(model, x)
