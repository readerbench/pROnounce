import logging
import sys

from flask import Flask, abort, jsonify, request
from flask_cors import CORS
import numpy as np

from audio_processor import AudioProcessor
from transformer import build_model, phoneme_index, phoneme_symbols, predict

app = Flask(__name__)

# app = Api()#app = flask_app)
# app.init_app(flask_app)

# name_space = app.namespace('main', description='Lib2Life APIs')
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
model.load_weights("/Users/stefan/Nextcloud/Projects/Pronounce/models/transformer.186-0.021")
    
@app.route("/upload-book", methods=["POST"])
def upload_book():
    if 'file' not in request.files:
        logging.error("Recording not provided\n")
        abort(400)
    recording = request.files['file']
    spectrogram = ap(recording.stream.read())
    target = ["<ro_RO>"] + request.data["phonemes"] + ["<end>"]
    target = np.array([phoneme_index[f] for f in target])
    scores = predict(model, spectrogram, target)
    result = {
        "scores": scores
    }
    return generate_response(jsonify(result))

if __name__ == '__main__':
    set_logger()
    # run Flask server
    app.run(host="localhost", port=8000)
