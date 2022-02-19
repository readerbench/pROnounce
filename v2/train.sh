#!/bin/sh
export TF_CUDNN_RESET_RND_GEN_STATE=1
export CUDA_VISIBLE_DEVICES=$1
python seq2seq.py