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
    
def get_angles(pos, i, d_model):
    angle_rates = 1 / np.power(10000, (2 * (i//2)) / np.float32(d_model))
    return pos * angle_rates

def positional_encoding(position, d_model):
    angle_rads = get_angles(np.arange(position)[:, np.newaxis],
                            np.arange(d_model)[np.newaxis, :],
                            d_model)

    # apply sin to even indices in the array; 2i
    angle_rads[:, 0::2] = np.sin(angle_rads[:, 0::2])

    # apply cos to odd indices in the array; 2i+1
    angle_rads[:, 1::2] = np.cos(angle_rads[:, 1::2])

    pos_encoding = angle_rads[np.newaxis, ...]

    return tf.cast(pos_encoding, dtype=tf.float32)

def create_look_ahead_mask(size):
    mask = 1 - tf.linalg.band_part(tf.ones((size, size)), -1, 0)
    return mask  # (seq_len, seq_len)

class EncoderLayer(tf.keras.layers.Layer):
    def __init__(self, d_model, num_heads, dff, rate=0.1):
        super(EncoderLayer, self).__init__()

        self.mha = MultiHeadAttention(num_heads, d_model)
        self.ffn = tf.keras.Sequential([
            tf.keras.layers.Dense(dff, activation='relu'),  # (batch_size, seq_len, dff)
            tf.keras.layers.Dense(d_model)  # (batch_size, seq_len, d_model)
        ])
        
        self.layernorm1 = tf.keras.layers.LayerNormalization(epsilon=1e-6)
        self.layernorm2 = tf.keras.layers.LayerNormalization(epsilon=1e-6)

        self.dropout1 = tf.keras.layers.Dropout(rate)
        self.dropout2 = tf.keras.layers.Dropout(rate)
        self.supports_masking = True

    def call(self, x, training, mask):
        mask = tf.cast(tf.expand_dims(mask, axis=-1), dtype=tf.int32)
        attention_mask = tf.matmul(mask, mask, transpose_b=True)
        attn_output = self.mha(x, x, x, attention_mask=attention_mask)  # (batch_size, input_seq_len, d_model)
        attn_output = self.dropout1(attn_output, training=training)
        out1 = self.layernorm1(x + attn_output)  # (batch_size, input_seq_len, d_model)

        ffn_output = self.ffn(out1)  # (batch_size, input_seq_len, d_model)
        ffn_output = self.dropout2(ffn_output, training=training)
        out2 = self.layernorm2(out1 + ffn_output)  # (batch_size, input_seq_len, d_model)

        return out2

class DecoderLayer(tf.keras.layers.Layer):
    def __init__(self, d_model, num_heads, dff, rate=0.1):
        super(DecoderLayer, self).__init__()

        self.mha1 = MultiHeadAttention(num_heads, d_model)
        self.mha2 = MultiHeadAttention(num_heads, d_model)

        self.ffn = tf.keras.Sequential([
            tf.keras.layers.Dense(dff, activation='relu'),  # (batch_size, seq_len, dff)
            tf.keras.layers.Dense(d_model)  # (batch_size, seq_len, d_model)
        ])

        self.layernorm1 = tf.keras.layers.LayerNormalization(epsilon=1e-6)
        self.layernorm2 = tf.keras.layers.LayerNormalization(epsilon=1e-6)
        self.layernorm3 = tf.keras.layers.LayerNormalization(epsilon=1e-6)

        self.dropout1 = tf.keras.layers.Dropout(rate)
        self.dropout2 = tf.keras.layers.Dropout(rate)
        self.dropout3 = tf.keras.layers.Dropout(rate)

    def call(self, inputs, training, mask=None):
        # enc_output.shape == (batch_size, input_seq_len, d_model)
        x, enc_output = inputs
        if mask is not None:
            dec_mask, enc_mask = mask
        if dec_mask is None:
            dec_mask = tf.ones((tf.shape(x)[0], tf.shape(x)[1]), dtype=tf.bool) 
        if enc_mask is None:
            enc_mask = tf.ones((tf.shape(enc_output)[0], tf.shape(enc_output)[1]), dtype=tf.bool)
        look_ahead = tf.expand_dims(tf.sequence_mask(tf.range(1, tf.shape(x)[1] + 1)), 0)
        look_ahead = tf.repeat(look_ahead, tf.shape(x)[0], axis=0)
        look_ahead = tf.math.logical_and(look_ahead, tf.expand_dims(dec_mask, axis=-1))

        attn1 = self.mha1(x, x, x, attention_mask=look_ahead)  # (batch_size, target_seq_len, d_model)
        attn1 = self.dropout1(attn1, training=training)
        out1 = self.layernorm1(attn1 + x)

        enc_mask = tf.cast(tf.expand_dims(enc_mask, axis=-1), dtype=tf.int32)
        dec_mask = tf.cast(tf.expand_dims(dec_mask, axis=-1), dtype=tf.int32)
        attention_mask = tf.matmul(dec_mask, enc_mask, transpose_b=True)
        
        attn2 = self.mha2(out1, enc_output, enc_output, attention_mask=attention_mask)
        attn2 = self.dropout2(attn2, training=training)
        out2 = self.layernorm2(attn2 + out1)  # (batch_size, target_seq_len, d_model)

        ffn_output = self.ffn(out2)  # (batch_size, target_seq_len, d_model)
        ffn_output = self.dropout3(ffn_output, training=training)
        out3 = self.layernorm3(ffn_output + out2)  # (batch_size, target_seq_len, d_model)
        return out3

    def compute_mask(self, inputs, mask=None):
        if mask is None:
            return None
        return mask[0]

class Encoder(tf.keras.layers.Layer):
    def __init__(self, num_layers, d_model, num_heads, dff,
                maximum_position_encoding, rate=0.1):
        super(Encoder, self).__init__()

        self.d_model = d_model
        self.num_layers = num_layers

        self.pos_encoding = positional_encoding(maximum_position_encoding,
                                                self.d_model)

        self.enc_layers = [EncoderLayer(d_model, num_heads, dff, rate)
                        for _ in range(num_layers)]

        self.dropout = tf.keras.layers.Dropout(rate)

    def call(self, x, training, mask):

        seq_len = tf.shape(x)[1]

        x += self.pos_encoding[:, :seq_len, :]

        x = self.dropout(x, training=training)

        for i in range(self.num_layers):
            x = self.enc_layers[i](x, training, mask)

        return x  # (batch_size, input_seq_len, d_model)

class Decoder(tf.keras.layers.Layer):
    def __init__(self, num_layers, d_model, num_heads, dff, target_vocab_size,
                maximum_position_encoding, rate=0.1):
        super(Decoder, self).__init__()

        self.d_model = d_model
        self.num_layers = num_layers

        self.embedding = tf.keras.layers.Embedding(target_vocab_size, d_model, mask_zero=True)
        self.pos_encoding = positional_encoding(maximum_position_encoding, d_model)

        self.dec_layers = [DecoderLayer(d_model, num_heads, dff, rate)
                        for _ in range(num_layers)]
        self.dropout = tf.keras.layers.Dropout(rate)

    def call(self, inputs, training, mask=None):
        dec_input, enc_output = inputs 
        seq_len = tf.shape(dec_input)[1]
        
        x = self.embedding(dec_input)  # (batch_size, target_seq_len, d_model)
        mask = x._keras_mask
        x *= tf.math.sqrt(tf.cast(self.d_model, tf.float32))
        x += self.pos_encoding[:, :seq_len, :]

        x = self.dropout(x, training=training)
        x._keras_mask = mask
        for i in range(self.num_layers):
            x = self.dec_layers[i]([x, enc_output], training)

        # x.shape == (batch_size, target_seq_len, d_model)
        return x

def build_model(num_features, num_tokens, cell_size=32, hidden_size=128):
    encoder_inputs = Input(shape=(None, num_features))
    input_length = tf.reduce_max(tf.range(1, tf.shape(encoder_inputs)[1] + 1) * tf.cast(tf.reduce_any(encoder_inputs != 0, axis=-1), dtype=tf.int32), axis=-1)
    x = Conv2D(32, 5, strides=2, padding="same", use_bias=True, activation="gelu")(tf.expand_dims(encoder_inputs, axis=-1))
    x = Conv2D(32, 5, padding="same", strides=(1, 2), activation="gelu")(x)
    # residual = x + residual
    cnn = Conv2D(32, 5, padding="same", strides=(1, 2), activation="gelu")(x)
    # cnn = residual + x
    # flattened_cnn = tf.reduce_max(cnn, axis=2)
    flattened_cnn = Reshape([-1, cnn.shape[-2] * cnn.shape[-1]])(cnn)
    flattened_cnn = LayerNormalization()(flattened_cnn)
    len = (input_length + 3) // 2
    max_len = tf.cast(tf.math.ceil(tf.reduce_max(input_length) / 2), tf.int32)
    mask = tf.sequence_mask(tf.minimum(len, max_len), max_len)
    masked_cnn = Masking()(flattened_cnn * tf.expand_dims(tf.cast(mask, tf.float32), axis=-1))
    masked_cnn = Dropout(0.1)(masked_cnn)
    reduced_features = TimeDistributed(Dense(cell_size, activation="gelu"))(masked_cnn)
    encoder = Encoder(4, cell_size, 4, cell_size, 128)
    encoder_outputs = encoder(reduced_features)
    decoder_inputs = Input(shape=(None,), dtype=tf.int32)
    decoder = Decoder(4, cell_size, 4, cell_size, num_tokens, 32)
    decoder_outputs = decoder([decoder_inputs, encoder_outputs])
    hidden = TimeDistributed(Dense(hidden_size, activation="gelu"))(decoder_outputs)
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
            x = x.squeeze().transpose()
            x = x[~np.all(x == 0, axis=1)]
            x = np.expand_dims(x.transpose(), axis=0)
            if noise:
                x = noise_generator(from_numpy(x)).numpy().squeeze().transpose()
            else:
                x = x.squeeze().transpose()
            
            yield ((x, y[:-1]), y[1:])
    return generator

class CustomSchedule(tf.keras.optimizers.schedules.LearningRateSchedule):
    def __init__(self, d_model, warmup_steps=4000):
        super(CustomSchedule, self).__init__()

        self.d_model = d_model
        self.d_model = tf.cast(self.d_model, tf.float32)

        self.warmup_steps = warmup_steps

    def __call__(self, step):
        arg1 = tf.math.rsqrt(step)
        arg2 = step * (self.warmup_steps ** -1.5)

        return tf.math.rsqrt(self.d_model) * tf.math.minimum(arg1, arg2)

def train():
    # with open("/Users/stefan/Nextcloud/Projects/Pronounce/features.pkl", "rb") as f:
    with open("../dataset/features.pkl", "rb") as f:
        dataset = pickle.load(f)
    # with open("/Users/stefan/Nextcloud/Projects/Pronounce/en_features.pkl", "rb") as f:
    # with open("../dataset/en_features.pkl", "rb") as f:
    #     dataset += pickle.load(f)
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
    train_dataset = train_dataset.shuffle(100000).padded_batch(batch_size)
    test_dataset = tf.data.Dataset.from_generator(
        dataset_generator(x[:10000], y[:10000]),
        output_signature=(
            (tf.TensorSpec(shape=(None, 128), dtype=tf.float32), tf.TensorSpec(shape=(None,), dtype=tf.int32)), 
            tf.TensorSpec(shape=(None,), dtype=tf.int32)))
    test_dataset = test_dataset.padded_batch(batch_size)

    model = build_model(128, len(phoneme_symbols) + 1, cell_size=256, hidden_size=128)
    # model.summary()
    learning_rate = CustomSchedule(256)
    optimizer = tf.keras.optimizers.Adam(learning_rate, beta_1=0.9, beta_2=0.98,
                                     epsilon=1e-9)
    model.compile(optimizer=optimizer, loss='sparse_categorical_crossentropy', metrics=["accuracy"])

    model_checkpoint = tf.keras.callbacks.ModelCheckpoint(
        "../models/transformer.{epoch:03d}-{val_loss:.3f}", monitor='val_loss', verbose=0, save_best_only=True,
        save_weights_only=True, mode='auto', save_freq='epoch')
    model.fit(x=train_dataset, epochs=200, validation_data=test_dataset, verbose=2, callbacks=[model_checkpoint])
    # for entry in train_dataset:
    #     model(entry[0])
    #     break

def predict(model: tf.keras.Model, spectrogram: np.ndarray, target: np.ndarray) -> List[float]:
    spectrogram = spectrogram.transpose()
    spectrogram = spectrogram[~np.all(spectrogram == 0, axis=1)]
    spectrogram = np.expand_dims(spectrogram.transpose(), axis=0)
    target = np.expand_dims(target, axis=0)
    logits = model([spectrogram, target[:, :-1]])
    probs = [float(logits[0][i, f]) for i, f in enumerate(target[0, 1:-1])]
    ranks = [
        len(phoneme_symbols) + 1 - logits[0,i].numpy().argsort().argsort()[target[0,i+1]]
        for i in range(target.shape[1] - 1)
    ]
    best = tf.argmax(logits[0, :-1], axis=-1).numpy()
    best = [phoneme_symbols[b-1] for b in best]
    for b, r, p in zip(best, ranks, probs):
        print(b,r,p)
    result = []
    for r, p in zip(ranks, probs):
        if p > 0.4 or r <= 2:
            result.append(3)
        elif p > 0.05 or r <= 4:
            result.append(2)
        else:
            result.append(1)
    return result
        

if __name__ == "__main__":
    train()
    # with open("/Users/stefan/Nextcloud/Projects/Pronounce/features.pkl", "rb") as f:
    #     dataset = pickle.load(f)

    # model = build_model(128, len(phoneme_symbols) + 1, cell_size=256, hidden_size=128)
    # model.load_weights("../models/transformer.186-0.021")
    # ap = AudioProcessor()
    # target = ["<ro_RO>", "f", "i", "g", "u", "r", "j", "i", "n", "aa", "<end>"]
    # target = np.array([phoneme_index[f] for f in target])
    # predict(model, ap("../figurina-mod.wav"), target)
    # x = dataset[0]["mel_spectrogram"].squeeze().transpose()
    # print(dataset[0]["phonemes"])
    # predict(model, x)
