from flask import Blueprint, send_from_directory, request
from config import configuration

module = Blueprint('file', __name__)


@module.route('/file/')
@module.route('/file/<path:path>')
def index(path=None):
    if not path:
        path = request.args.get("path")
    if path:
        return send_from_directory(configuration.UPLOAD_FOLDER, path=path)
    else:
        return ""
