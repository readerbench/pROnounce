import logging

import torchaudio
from dp.model.model import load_checkpoint
from dp.model.predictor import Predictor

from text_transform import TextTransform


class Preprocessor():
    def __init__(self,
                 target_sample_rate=16000,
                 n_fft=1024,
                 hop_length=512,
                 phonemes_model_path=None
                 ):
        # Audio processing
        self.target_sample_rate = target_sample_rate
        self.resamplers = {}
        self.mel_spectrogramer = torchaudio.transforms.MelSpectrogram(
            sample_rate=target_sample_rate,
            n_fft=n_fft,
            hop_length=hop_length,
            norm="slaney",
        )

        # Words to phonemes
        model, checkpoint = load_checkpoint(phonemes_model_path, device='cpu')
        preprocessor = checkpoint["preprocessor"]
        self.phonemes_predictor = Predictor(model=model, preprocessor=preprocessor)

        # Phoneme processing
        phoneme_symbols = checkpoint["config"]["preprocessing"]["phoneme_symbols"]
        self.text_transformer = TextTransform(phoneme_symbols)

    def __call__(self, inputs, lang=None):
        """
        Prepares a list of inputs (audio_path, text) for processing.
        """

        logging.debug("Phonemizing transcripts")
        transcripts = list(map(lambda input: input[1], inputs))
        phonemes_predictions = self.phonemes_predictor(words=transcripts, lang=lang)

        logging.debug("Preprocessing audio and text")
        for (audio_path, transcript), phonemes_prediction in zip(inputs, phonemes_predictions):
            try:
                waveform, sample_rate = torchaudio.load(audio_path)
                if not sample_rate in self.resamplers:
                    self.resamplers[sample_rate] = torchaudio.transforms.Resample(sample_rate, self.target_sample_rate, dtype=waveform.dtype)
                waveform, sample_rate = self.resamplers[sample_rate](waveform), self.target_sample_rate

                yield {
                    "audio_path": audio_path,
                    "transcript": transcript,
                    "phonemes": phonemes_prediction.phoneme_tokens,
                    # "phonemes_int": self.text_transformer.str_to_int(phonemes_prediction.phoneme_tokens[1:-1]),
                    "waveform": waveform.numpy(),
                    "sample_rate": sample_rate,
                    "mel_spectrogram": self.mel_spectrogramer(waveform).numpy(),
                }
            except:
                print(audio_path)
