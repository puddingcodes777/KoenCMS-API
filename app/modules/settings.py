from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, desc, or_
from datetime import datetime
from app import db, jsonschema
from app.db_models.settings import Settings, Redirection
from app.helpers.models import ReturnData, ErrorCode, UserPermission
from app.helpers.decorators import control_allowed_action
from app.helpers.redis_helper import set_redis

module = Blueprint('settings', __name__, url_prefix='/settings')


@module.route('/settings-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.settings_settings_get)
def settings_get():
    res = ReturnData()
    record_data = Settings.query.filter(and_(Settings.is_delete == False)).first()
    res.data = record_data
    return res.serialize(child=True)


@module.route('/settings-save', methods=['POST'])
@jsonschema.validate('settings', 'settings_save')
@control_allowed_action(permission=UserPermission.settings_settings_save)
def settings_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = Settings.query.filter(and_(Settings.is_delete == False)).first()
    if not record:
        record = Settings()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.website_title = req.get("website_title")
    record.head_codes = req.get("head_codes")
    record.body_codes = req.get("body_codes")
    record.head_content = req.get("head_content")
    record.footer_content = req.get("footer_content")

    record.facebook_url = req.get("facebook_url")
    record.twitter_url = req.get("twitter_url")
    record.instagram_url = req.get("instagram_url")

    db.session.add(record)
    db.session.commit()

    set_redis()

    res.data = record.id
    return res.serialize()


@module.route('/redirection-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.settings_redirection_list)
def redirection_list():
    res = ReturnData()

    data_list = Redirection.query \
        .with_entities(Redirection.id,
                       Redirection.from_url,
                       Redirection.to_url,
                       Redirection.redirection_code,
                       Redirection.status) \
        .filter(Redirection.is_delete == False) \
        .order_by(desc(Redirection.id))

    data_list = data_list.filter(or_(Redirection.from_url.like(g.page_search),
                                     Redirection.to_url.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/redirection-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.settings_redirection_get)
def redirection_get():
    res = ReturnData()

    record_data = Redirection.query.filter(and_(Redirection.id == request.args.get("id"), Redirection.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/redirection-save', methods=['POST'])
@jsonschema.validate('settings', 'redirection_save')
@control_allowed_action(permission=UserPermission.settings_redirection_save)
def redirection_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = Redirection.query.filter(and_(Redirection.id == req.get("id"), Redirection.is_delete == False)).first()
    if not record:
        record = Redirection()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.from_url = req.get("from_url")
    record.to_url = req.get("to_url")
    record.redirection_code = req.get("redirection_code")
    record.status = req.get("status")

    db.session.add(record)
    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/redirection-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.settings_redirection_delete)
def redirection_delete():
    res = ReturnData()
    req = request.args

    record = Redirection.query.filter(and_(Redirection.id == req.get("id"), Redirection.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id

        db.session.add(record)
        db.session.commit()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()
