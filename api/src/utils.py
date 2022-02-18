import os
from datetime import datetime


def generate_path(prefix, suffix):
    path = None
    now = datetime.now()
    idx = 0

    while path is None or os.path.exists(path):
        path = prefix + "-" + now.strftime("%Y%m%d-%H%M%S")
        if idx > 0:
            path += "-" + str(idx)
        path += suffix

    return path


def replace_extension(filename, new_ext):
    return os.path.splitext(filename)[0] + new_ext
