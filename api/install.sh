#!/usr/bin/env bash

set -e

echo "Cloning kaldi-dnn-ali-gop"
git clone https://github.com/tbright17/kaldi-dnn-ali-gop.git /opt/kaldi-dnn-ali-gop || true

echo "Installing kaldi-dnn-ali-gop"
cp -R /opt/kaldi-dnn-ali-gop/src/{gop,gopbin} /opt/kaldi/src
cp -R /opt/kaldi-dnn-ali-gop/egs/gop-compute /opt/kaldi/egs

echo "Patching for kaldi-dnn-ali-gop"
cd /opt/kaldi
cat <<'EOF' | git apply --verbose
diff --git a/src/Makefile b/src/Makefile
index c50810297..dc6f80181 100644
--- a/src/Makefile
+++ b/src/Makefile
@@ -6,14 +6,14 @@ SHELL := /bin/bash
 
 SUBDIRS = base matrix util feat cudafeat tree gmm transform \
           fstext hmm lm decoder lat kws cudamatrix nnet \
-          bin fstbin gmmbin fgmmbin featbin cudafeatbin \
+          bin fstbin gmmbin gop gopbin fgmmbin featbin cudafeatbin \
           nnetbin latbin sgmm2 sgmm2bin nnet2 nnet3 rnnlm chain nnet3bin nnet2bin kwsbin \
           ivector ivectorbin online2 online2bin lmbin chainbin rnnlmbin \
           cudadecoder cudadecoderbin
 
 MEMTESTDIRS = base matrix util feat cudafeat tree gmm transform \
           fstext hmm lm decoder lat nnet kws chain \
-          bin fstbin gmmbin fgmmbin featbin cudafeatbin \
+          bin fstbin gmmbin gop gopbin fgmmbin featbin cudafeatbin \
           nnetbin latbin sgmm2 nnet2 nnet3 rnnlm nnet2bin nnet3bin sgmm2bin kwsbin \
           ivector ivectorbin online2 online2bin lmbin
 
@@ -143,8 +143,8 @@ $(EXT_SUBDIRS) : checkversion kaldi.mk mklibdir ext_depend
 ### Dependency list ###
 # this is necessary for correct parallel compilation
 #1)The tools depend on all the libraries
-bin fstbin gmmbin fgmmbin sgmm2bin featbin cudafeatbin nnetbin nnet2bin nnet3bin chainbin latbin ivectorbin lmbin kwsbin online2bin rnnlmbin cudadecoderbin: \
- base matrix util feat cudafeat tree gmm transform sgmm2 fstext hmm \
+bin fstbin gmmbin gopbin fgmmbin sgmm2bin featbin cudafeatbin nnetbin nnet2bin nnet3bin chainbin latbin ivectorbin lmbin kwsbin online2bin rnnlmbin cudadecoderbin: \
+ base matrix util feat cudafeat tree gmm gop transform sgmm2 fstext hmm \
  lm decoder lat cudamatrix nnet nnet2 nnet3 ivector chain kws online2 rnnlm \
  cudadecoder
 
@@ -155,6 +155,7 @@ util: base matrix
 feat: base matrix util gmm transform tree
 tree: base util matrix
 gmm: base util matrix tree
+gop: base util matrix lat gmm hmm tree transform cudamatrix fstext decoder nnet3
 transform: base util matrix gmm tree
 sgmm2: base util matrix gmm tree transform hmm
 fstext: base util matrix tree
EOF

echo "Building kaldi-dnn-ali-gop"
cd /opt/kaldi/src && make -j $(nproc)

echo "Installing Python dependencies"
pip install -r /app/requirements.txt
