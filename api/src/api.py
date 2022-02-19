import json
import os
import subprocess
from random import randint

from flask import Flask, request

from utils import generate_path, replace_extension

STORAGE = "/app/uploads"
""" Path where all submitted files are saved """

def create_app():
    app = Flask(__name__)
    """ Main app instance """


    @app.route("/")
    def hello_world():
        return "Hello, World!"


    @app.route("/decode", methods=["POST"])
    def decode():
        file = request.files["file"]
        word = request.form["word"] if "word" in request.form else ""

        # Saving audio file
        path = generate_path(os.path.join(STORAGE, "audio"), os.path.splitext(file.filename)[1])
        file.save(path)

        # Saving metadata
        with open(replace_extension(path, ".json"), "w") as f:
            f.write(json.dumps(request.form))

        # Invoke Kaldi
        process = subprocess.run(
            ["./run_gop.sh", path, word],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd="/opt/kaldi/egs/ro/s5",
            timeout=10,
        )

        # run_gop.sh already prints a JSON, simply pass that to the client
        return process.stdout.decode("utf-8")

    return app
