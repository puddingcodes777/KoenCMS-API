from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, desc, or_
from datetime import datetime
from sqlalchemy.orm import aliased
from app import db, jsonschema
from app.db_models.menu import Menu, MenuLanguage
from app.db_models.language import Language
from app.helpers.models import ReturnData, ErrorCode, UserPermission
from app.helpers.decorators import control_allowed_action
from app.helpers.redis_helper import set_redis
from app.helpers.extensions import base64_file_create

module = Blueprint('menu', __name__, url_prefix='/menu')


@module.route('/menu-list', methods=['GET'])
# @control_allowed_action(permission=UserPermission.menu_menu_list)
def menu_list():
    res = ReturnData()

    menu_language = aliased(Language)

    data_list = Menu.query \
        .join(MenuLanguage, MenuLanguage.menu_id == Menu.id) \
        .join(menu_language, menu_language.id == MenuLanguage.language_id) \
        .with_entities(Menu.id,
                       Menu.order_number,
                       MenuLanguage.title.label("menu_title"),
                       Menu.menu_group,
                       Menu.status) \
        .filter(and_(Menu.is_delete == False,
                     menu_language.main_language == True)) \
        .order_by(desc(Menu.id))

    data_list = data_list.filter(or_(MenuLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()

@module.route('/menu-group', methods=['GET'])
# @control_allowed_action(permission=UserPermission.menu_menu_list)
def menu_group():
    res = ReturnData()
    menu_group = request.args.get("menu_group")
    menu_group = menu_group.split(',')

    menu_language = aliased(Language)

    data_list = Menu.query \
        .join(MenuLanguage, MenuLanguage.menu_id == Menu.id) \
        .join(menu_language, menu_language.id == MenuLanguage.language_id) \
        .with_entities(Menu.id,
                       Menu.order_number,
                       MenuLanguage.title.label("menu_title"),
                       MenuLanguage.link,
                       MenuLanguage.link_type,
                       Menu.link_target,
                       Menu.main_menu_id,
                       Menu.menu_group,
                       Menu.status) \
        .filter(and_(Menu.is_delete == False,
                     menu_language.main_language == True,
                     Menu.menu_group.in_(menu_group))) \
        .order_by(Menu.order_number)

    data_list = data_list.filter(or_(MenuLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/menu-get', methods=['GET'])
# @control_allowed_action(permission=UserPermission.menu_menu_get)
def menu_get():
    res = ReturnData()

    record_data = Menu.query.filter(and_(Menu.id == request.args.get("id"), Menu.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/menu-save', methods=['POST', 'PUT'])
@jsonschema.validate('menu', 'menu_save')
@control_allowed_action(permission=UserPermission.menu_menu_save)
def menu_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = Menu.query.filter(and_(Menu.id == req.get("id"), Menu.is_delete == False)).first()
    if not record:
        record = Menu()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.menu_group = req.get("menu_group")
    record.main_menu_id = None if req.get("main_menu_id") == "" else req.get("main_menu_id")
    record.order_number = req.get("order_number")
    record.link_target = req.get("link_target")
    record.status = req.get("status")

    db.session.add(record)
    db.session.flush()

    for language in req.get("languages"):
        language_record = MenuLanguage.query \
            .filter(and_(MenuLanguage.menu_id == record.id,
                         MenuLanguage.language_id == language["language_id"],
                         MenuLanguage.is_delete == False)) \
            .first()

        if not language_record:
            language_record = MenuLanguage()

            language_record.created_date = datetime.now()
            language_record.created_by_id = g.user.id
        else:
            language_record.modified_date = datetime.now()
            language_record.modified_by_id = g.user.id

        language_record.menu_id = record.id
        language_record.language_id = language["language_id"]
        language_record.title = language["title"]
        language_record.link_type = language["link_type"]
        language_record.link = language["link"] if language["link"] else ''
        language_record.image_url = language["image_url"]
        language_record.mobile_image_url = language["mobile_image_url"]

        if language.get("imageBase64"):
            image_url = base64_file_create(file=language.get("imageBase64"), path="/menu")
            language_record.image_url = image_url

        if language.get("mobileImageBase64"):
            image_url = base64_file_create(file=language.get("mobileImageBase64"), path="/menu/mobile")
            language_record.mobile_image_url = image_url

        db.session.add(language_record)

    db.session.commit()

    set_redis()

    res.data = record.id
    return res.serialize()


@module.route('/menu-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.menu_menu_delete)
def menu_delete():
    res = ReturnData()
    req = request.args

    record = Menu.query.filter(and_(Menu.id == req.get("id"), Menu.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        languages = MenuLanguage.query.filter(and_(MenuLanguage.is_delete == False, MenuLanguage.menu_id == req.get("id"))).all()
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
