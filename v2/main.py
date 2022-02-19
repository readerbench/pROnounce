#!/usr/bin/env python3

import csv
import json
import logging
import os
import random

import torch
import torchaudio

from preprocessor import Preprocessor
from utils import SAMPLE_INPUTS

# -----------------------------------------------------------------------------

logging.basicConfig(level=logging.DEBUG)

# -----------------------------------------------------------------------------

LANG = "ro_RO"

BEST_PHONEMIZER_PATH = "dataset/phoneme-tools/g2p/checkpoints/best_model.pt"
"""
Pre-trained DeepPhonemizer model
"""

INPUTS_PATH = "dataset/all-data/speech/inputs-one-word.csv"
"""
CSV file with "path" (relative to ROOT_PATH, see below) and "transcript" columns
"""

ROOT_PATH = "dataset/all-data/speech"
"""
Path to where all recordings are stored
"""

# -----------------------------------------------------------------------------

def read_inputs(input_path):
    # Load patched transcripts
    transcripts_path = os.path.join(os.path.dirname(input_path), "transcripts.json")
    transcripts = {}
    if os.path.exists(transcripts_path):
        with open(transcripts_path) as file:
            transcripts = json.load(file)

    # Load recordings
    with open(input_path) as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["path"] in transcripts:
                row["transcript"] = transcripts[row["path"]]

            if len(row["transcript"]) > 0:
                yield row


logging.debug("Loading all inputs")
inputs = []
for input in read_inputs(INPUTS_PATH):
    inputs.append((os.path.join(ROOT_PATH, input["path"]), input["transcript"]))
random.shuffle(inputs)

logging.debug("Preprocessing {} inputs".format(len(inputs)))
preprocessor = Preprocessor(phonemes_model_path=BEST_PHONEMIZER_PATH)
inputs = list(preprocessor(inputs, lang=LANG))

# -----------------------------------------------------------------------------

print(len(inputs))
print(inputs[0])

import pickle
with open("dataset/features.pkl", "wb") as f:
  pickle.dump(inputs, f)