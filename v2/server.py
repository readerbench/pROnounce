import csv
from datetime import datetime
from io import BytesIO
import logging
import os
from shutil import copy
import subprocess
import sys
from tempfile import NamedTemporaryFile

from flask import Flask, abort, jsonify, request
from flask_cors import CORS
import numpy as np

from audio_processor import AudioProcessor
from transformer import build_model, phoneme_index, phoneme_symbols, predict

app = Flask(__name__)

# app = Api()#app = flask_app)
# app.init_app(flask_app)

CORS(app)


# @app.route("/")
def generate_response(response, code=200):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers',
                         'Origin, X-Requested-With, Accept,'
                         'Content-Type,Authorization,Access-Control-Allow-Origin,Cache-Control')
    response.headers.add('Access-Control-Allow-Methods',
                         'GET,PUT,POST,DELETE,OPTIONS,HEAD')
    return response, code


# Set logging INFO as default level
def set_logger():
    logging.getLogger().setLevel(logging.WARNING)

ap = AudioProcessor()
model = build_model(128, len(phoneme_symbols) + 1, cell_size=256, hidden_size=128)
# model.load_weights("C:\\Users\\stefan.ruseti\\Nextcloud\\Projects\\Pronounce\\models\\transformer-full_en")
model.load_weights("../dataset/models/transformer.182-0.021")
    
@app.route("/decode", methods=["POST", "OPTIONS"])
def decode():
    if request.method == 'POST':
        if 'file' not in request.files:
            logging.error("Recording not provided\n")
            abort(400)
        recording = request.files['file']
        # spectrogram = ap(BytesIO(recording.stream.read()))
        f = NamedTemporaryFile(mode="wb", delete=False)
        f.write(recording.stream.read())
        f.close()
        wav_f = NamedTemporaryFile(delete=False)
        wav_f.close()
        # subprocess.run(["C:\\Program Files\\ffmpeg-5.0-essentials_build\\bin\\ffmpeg", "-y", "-i", f.name, "-ar", "16000", "-ac", "1", "-f", "wav", wav_f.name])
        subprocess.run(["ffmpeg", "-y", "-i", f.name, "-ar", "16000", "-ac", "1", "-f", "wav", wav_f.name])
        os.remove(f.name)
        spectrogram = ap(wav_f.name)
        phonemes = request.form["phonemes"].split(",")
        if request.form["save"] == "true":
            user_id = request.form["id"]
            folder = f"../dataset/recordings/{user_id}"
            os.makedirs(folder, exist_ok=True)
            now = datetime.now()
            copy(wav_f.name, os.path.join(folder, f"{''.join(phonemes)}-{now.hour}{now.minute}.wav"))
        os.remove(wav_f.name)
        target = ["<ro_RO>"] + phonemes + ["<end>"]
        target = np.array([phoneme_index[f] for f in target])
        scores = predict(model, spectrogram, target)
        result = {
            "scores": scores
        }
        return generate_response(jsonify(result))
    else:
        return generate_response(jsonify({}))

@app.route("/feedback", methods=["POST", "OPTIONS"])
def save_feedback():
    if request.method == 'POST':
        user_id = request.json["id"]
        field = request.json["field"]
        value = request.json["value"]
        today = datetime.now()
        filename = f"../dataset/feedbacks/{today.day}-{today.month}.csv"
        with open(filename, "at") as f:
            writer = csv.writer(f)
            writer.writerow([user_id, field, value])
        return generate_response(jsonify({"success": True}))
    else:
        return generate_response(jsonify({}))

if __name__ == '__main__':
    set_logger()
    # run Flask server
    app.run(host="localhost", port=8000)
