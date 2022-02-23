from typing import Union
import numpy as np
import torchaudio

class AudioProcessor():

    def __init__(self):
        self.target_sample_rate=16000
        self.n_fft=1024
        self.hop_length=512
        self.mel_spectrogramer = torchaudio.transforms.MelSpectrogram(
            sample_rate=self.target_sample_rate,
            n_fft=self.n_fft,
            hop_length=self.hop_length,
            norm="slaney",
        )
        self.resamplers = {}
    
    def __call__(self, wav_file: Union[str, bytes]) -> np.ndarray:
        waveform, sample_rate = torchaudio.load(wav_file)
        if not sample_rate in self.resamplers:
            self.resamplers[sample_rate] = torchaudio.transforms.Resample(sample_rate, self.target_sample_rate, dtype=waveform.dtype)
        waveform, sample_rate = self.resamplers[sample_rate](waveform), self.target_sample_rate
        return self.mel_spectrogramer(waveform).numpy()[0].transpose()