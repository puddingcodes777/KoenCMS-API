from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, desc, or_
from datetime import datetime
from sqlalchemy.orm import aliased
from app import db, jsonschema
from app.db_models.slider import Slider, SliderLanguage
from app.db_models.language import Language
from app.helpers.models import ReturnData, ErrorCode, UserPermission
from app.helpers.decorators import control_allowed_action
from app.helpers.redis_helper import set_redis
from app.helpers.extensions import base64_file_create

module = Blueprint('slider', __name__, url_prefix='/slider')


@module.route('/slider-list', methods=['GET'])
# @control_allowed_action(permission=UserPermission.slider_list)
def slider_list():
    res = ReturnData()

    slider_language = aliased(Language)

    data_list = Slider.query \
        .join(SliderLanguage, SliderLanguage.slider_id == Slider.id) \
        .join(slider_language, slider_language.id == SliderLanguage.language_id) \
        .with_entities(Slider.id,
                       Slider.slider_group,
                       Slider.slider_type,
                       Slider.order_number,
                       SliderLanguage.title.label("slider_title"),
                       Slider.start_date,
                       Slider.end_date,
                       Slider.status) \
        .filter(and_(Slider.is_delete == False,
                     slider_language.main_language == True)) \
        .order_by(desc(Slider.id))

    data_list = data_list.filter(or_(SliderLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()

@module.route('/slider-group', methods=['GET'])
# @control_allowed_action(permission=UserPermission.slider_list)
def slider_group():
    res = ReturnData()

    slider_group = request.args.get("slider_group")
    slider_language = aliased(Language)

    data_list = Slider.query \
        .join(SliderLanguage, SliderLanguage.slider_id == Slider.id) \
        .join(slider_language, slider_language.id == SliderLanguage.language_id) \
        .with_entities(Slider.id,
                       Slider.slider_group,
                       Slider.slider_type,
                       Slider.order_number,
                       SliderLanguage.image_url,
                       SliderLanguage.title.label("slider_title"),
                       Slider.start_date,
                       Slider.end_date,
                       Slider.status) \
        .filter(and_(Slider.is_delete == False,
                     slider_language.main_language == True,
                     Slider.slider_group == slider_group)) \
        .order_by(Slider.order_number)

    data_list = data_list.filter(or_(SliderLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/slider-get', methods=['GET'])
# @control_allowed_action(permission=UserPermission.slider_get)
def slider_get():
    res = ReturnData()

    record_data = Slider.query.filter(and_(Slider.id == request.args.get("id"), Slider.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/slider-save', methods=['POST', 'PUT'])
@jsonschema.validate('slider', 'slider_save')
@control_allowed_action(permission=UserPermission.slider_save)
def slider_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = Slider.query.filter(and_(Slider.id == req.get("id"), Slider.is_delete == False)).first()
    if not record:
        record = Slider()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.slider_group = req.get("slider_group")
    record.slider_type = req.get("slider_type")
    record.order_number = req.get("order_number")
    record.start_date = req.get("start_date")
    record.end_date = req.get("end_date")
    record.link_target = req.get("link_target")
    record.status = req.get("status")

    db.session.add(record)
    db.session.flush()

    for language in req.get("languages"):
        language_record = SliderLanguage.query \
            .filter(and_(SliderLanguage.slider_id == record.id,
                         SliderLanguage.language_id == language["language_id"],
                         SliderLanguage.is_delete == False)) \
            .first()

        if not language_record:
            language_record = SliderLanguage()

            language_record.created_date = datetime.now()
            language_record.created_by_id = g.user.id
        else:
            language_record.modified_date = datetime.now()
            language_record.modified_by_id = g.user.id

        language_record.slider_id = record.id
        language_record.language_id = language["language_id"]
        language_record.title = language["title"]
        language_record.description = language["description"]
        language_record.link_type = language["link_type"]
        language_record.link = language["link"] if language["link"] else ''
        language_record.image_url = language["image_url"]
        language_record.mobile_image_url = language["mobile_image_url"]

        if language.get("imageBase64"):
            image_url = base64_file_create(file=language.get("imageBase64"), path="/slider")
            language_record.image_url = image_url

        if language.get("mobileImageBase64"):
            image_url = base64_file_create(file=language.get("mobileImageBase64"), path="/slider/mobile")
            language_record.mobile_image_url = image_url

        db.session.add(language_record)

    db.session.commit()

    set_redis()

    res.data = record.id
    return res.serialize()


@module.route('/slider-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.slider_delete)
def slider_delete():
    res = ReturnData()
    req = request.args

    record = Slider.query.filter(and_(Slider.id == req.get("id"), Slider.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        languages = SliderLanguage.query.filter(and_(SliderLanguage.is_delete == False, SliderLanguage.slider_id == req.get("id"))).all()
        for language in languages:
            language.is_delete = True
            language.deleted_date = datetime.now()
            language.deleted_by_id = g.user.id
            db.session.add(language)

        db.session.commit()

        set_redis()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()
