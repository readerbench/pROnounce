#!/bin/bash
cd web
npm run serve &
cd ../v2
export TF_FORCE_GPU_ALLOW_GROWTH=true
python3 server.py