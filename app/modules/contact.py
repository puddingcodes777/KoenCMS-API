from flask import Blueprint, request
from app.helpers.models import ReturnData
from app.helpers.mail_helper import MailHelper

module = Blueprint('contact', __name__, url_prefix='/contact')


@module.route('/submit', methods=['POST'])
def submit():
    res = ReturnData()
    req = request.get_json(request.data)

    MailHelper().send_contact_info(first_name=req["name"], email=req["email"], message=req["message"])

    res.data = True
    res.status = "success"
    return res.serialize()
