#!/usr/bin/env bash

# Creates a single `.tar.gz` archive with all files necessary for training the
# model: DeepPhonemizer model, audio files and their metadata in a CSV file.

set -e

dataset=dataset.tar.gz
manifest=manifest.txt

best_phonemizer_path=/opt/danungureanu/phoneme-tools/g2p/checkpoints/best_model.pt # same as BEST_PHONEMIZER_PATH
inputs_path=/opt/danungureanu/all-data/speech/inputs-one-word.csv # same as INPUTS_PATH
root_path=/opt/danungureanu/all-data/speech # same as ROOT_PATH

rm -f $manifest
echo $best_phonemizer_path >> $manifest
echo $inputs_path >> $manifest
tail -n +2 $inputs_path | cut -d',' -f3 | sed -e "s@^@$root_path/@" >> $manifest

tar -czvf $dataset -T $manifest
