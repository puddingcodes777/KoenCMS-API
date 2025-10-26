from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_
from werkzeug.security import check_password_hash
from app import db, jsonschema
from app.db_models.user import User, UserAccessToken
from app.helpers.models import ReturnData, RecordStatus, ErrorCode, UserPermission
from app.helpers.extensions import generate_string_code
from app.helpers.decorators import control_allowed_action

module = Blueprint('auth', __name__, url_prefix='/auth')


@module.route('/user-login', methods=['POST'])
@jsonschema.validate('auth', 'user_login')
def user_login():
    req = request.json
    res = ReturnData()
    user = User.query.filter(and_(User.email == req["email"],
                                  User.status == RecordStatus.active,
                                  User.is_delete == False)).first()
    if user and check_password_hash(user.password_hash, req["password"]):
        access_token = generate_string_code(ranges=128)

        user_access_token = UserAccessToken(user_id=user.id, token=access_token, ip_address=g.ip_address, user_agent=g.web_agent)
        user_access_token.created_by_id = user.id
        db.session.add(user_access_token)
        db.session.commit()

        res.data = {"user": user, "token": {"token": access_token, 'token_expire_date': user_access_token.expire_date}}
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, error_code=ErrorCode.login_fail)
    return res.serialize(child=True, fields=["password_hash", "password", "verify_password"])


@module.route('/user-logout', methods=['POST'])
@control_allowed_action(permission=UserPermission.none)
def user_logout():
    res = ReturnData()
    token = UserAccessToken.query.filter(and_(UserAccessToken.token == g.access_token, UserAccessToken.user_id == g.user.id)).first()
    if not token:
        return res.serialize(status_code=HTTPStatus.NOT_FOUND, error_code=ErrorCode.user_not_found)

    token.status = RecordStatus.passive
    db.session.add(token)
    db.session.commit()

    res.data = True
    return res.serialize()
