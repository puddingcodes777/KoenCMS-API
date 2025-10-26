from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, or_
from datetime import datetime
from app import db, jsonschema
from app.db_models.language import Language
from app.helpers.models import ReturnData, ErrorCode, UserPermission
from app.helpers.extensions import base64_file_create
from app.helpers.decorators import control_allowed_action

module = Blueprint('language', __name__, url_prefix='/language')


@module.route('/list', methods=['GET'])
@control_allowed_action(permission=UserPermission.language_list)
def list():
    res = ReturnData()

    data_list = Language.query \
        .with_entities(Language.id,
                       Language.order_number,
                       Language.code,
                       Language.name,
                       Language.main_language,
                       Language.panel_status,
                       Language.website_status) \
        .filter(Language.is_delete == False) \
        .order_by(Language.id)

    data_list = data_list.filter(or_(Language.code.like(g.page_search),
                                     Language.name.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/get', methods=['GET'])
@control_allowed_action(permission=UserPermission.language_get)
def get():
    res = ReturnData()

    record_data = Language.query.filter(and_(Language.id == request.args.get("id"), Language.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/save', methods=['POST', 'PUT'])
@jsonschema.validate('language', 'save')
@control_allowed_action(permission=UserPermission.language_save)
def save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = Language.query.filter(and_(Language.id == req.get("id"), Language.is_delete == False)).first()
    if not record:
        record = Language()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.order_number = req.get("order_number")
    record.code = req.get("code")
    record.name = req.get("name")
    record.main_language = req.get("main_language")
    record.panel_status = req.get("panel_status")
    record.website_status = req.get("website_status")

    if req.get("imageBase64"):
        image_url = base64_file_create(file=req.get("imageBase64"), path="/language")
        record.image_url = image_url

    db.session.add(record)
    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.language_delete)
def delete():
    res = ReturnData()
    req = request.args

    record = Language.query.filter(and_(Language.id == req.get("id"), Language.is_delete == False)).first()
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
