import os
from werkzeug.utils import secure_filename


def allowed_file(filename, allowed):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


def safe_filename(filename):
    return secure_filename(filename) or "upload"
