import logging
import traceback
import sentry_sdk
from http import HTTPStatus
from config import configuration
from flask_sqlalchemy import SQLAlchemy
from flask import Flask, render_template, request, g
from flask_jsonschema import JsonSchema, ValidationError
from app.helpers.extensions import get_remote_addr
from app.helpers.models import ReturnData, ErrorCode
from logging.handlers import TimedRotatingFileHandler
from sentry_sdk.integrations.logging import LoggingIntegration

app = Flask(__name__)
app.config.from_object(configuration)
db = SQLAlchemy(app=app)

from app.db_models import *

with app.app_context():
    db.create_all()

app.config.from_object(__name__)
app.config.update(configuration.__dict__)
jsonschema = JsonSchema(app)

# logging
logger = logging.getLogger("app-logger")
logger.setLevel(logging.INFO)


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/health')
def health():
    return "OK", 200


if configuration.IS_PRODUCTION:
    handler = TimedRotatingFileHandler(configuration.LOG_DIR_PATH, 'midnight', 1, backupCount=5)
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    sentry_logging = LoggingIntegration(level=logging.INFO, event_level=logging.INFO)
    sentry_sdk.init(dsn=configuration.SENTRY_DSN, integrations=[sentry_logging], traces_sample_rate=1.0)


@app.before_request
def before_request():
    g.access_token = request.headers.get('Authorization', None)
    g.api_key = request.headers.get('Api-Key', None)
    g.site_language_code = request.headers.get('Site-Language', "EN")
    g.page_number = int(request.args.get('start', 1))
    g.page_length = int(request.args.get('length', 1000000))
    g.page_search = "%{}%".format(request.args.get('search', ""))
    g.web_agent = request.headers.get('Web-Agent') if request.headers.get('Web-Agent') else None
    g.ip_address = request.headers.get('Ip-Address') if request.headers.get('Ip-Address') else None


@app.after_request
def after_request(response):
    header = response.headers
    header['Access-Control-Allow-Origin'] = '*'
    header['Access-Control-Allow-Headers'] = '*'
    header['Access-Control-Allow-Methods'] = '*'
    return response


@app.errorhandler(ValidationError)
def on_validation_error(e):
    resp = ReturnData()
    message = e.schema.get("messages", e.message)
    message = message if isinstance(message, str) else message.get(e.validator, e.message)
    if configuration.IS_PRODUCTION:
        err = traceback.format_exc()
        logger.error(str(err))
    else:
        print(str(message))
    resp.error_message = message
    resp.error_code = ErrorCode.validate_error
    return resp.serialize(HTTPStatus.BAD_REQUEST)


@app.errorhandler(Exception)
def server_error(error):
    res = ReturnData()
    if configuration.IS_PRODUCTION:
        err = traceback.format_exc()
        logger.error(str(err))
    else:
        print(str(error))
    res.error_message = str(error)
    return res.serialize(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, error_code=ErrorCode.error)


from app.modules.auth import module as auth_module
from app.modules.user import module as user_module
from app.modules.language import module as language_module
from app.modules.settings import module as settings_module
from app.modules.menu import module as menu_module
from app.modules.slider import module as slider_module
from app.modules.address import module as address_module
from app.modules.content import module as content_module
from app.modules.media import module as media_module
from app.modules.file import module as file_module
from app.modules.contact import module as contact_module
from app.modules.forms import module as forms_module

app.register_blueprint(auth_module)
app.register_blueprint(user_module)
app.register_blueprint(language_module)
app.register_blueprint(settings_module)
app.register_blueprint(menu_module)
app.register_blueprint(slider_module)
app.register_blueprint(address_module)
app.register_blueprint(content_module)
app.register_blueprint(media_module)
app.register_blueprint(file_module)
app.register_blueprint(contact_module)
app.register_blueprint(forms_module)
