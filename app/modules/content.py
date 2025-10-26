from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, desc, or_
from datetime import datetime
from sqlalchemy.orm import aliased
from app import db, jsonschema
from app.db_models.content import ContentCategory, ContentCategoryLanguage, Content, ContentLanguage, ContentCategories, ContentCategoryImage, ContentImage
from app.db_models.language import Language
from app.helpers.media_helper import MediaHelper
from app.helpers.models import ReturnData, ErrorCode, UserPermission, MediaType, ImageType, RecordStatus
from app.helpers.decorators import control_allowed_action
from app.helpers.slug_helper import SlugHelper
from app.helpers.redis_helper import set_redis
from app.helpers.extensions import base64_file_create

module = Blueprint('content', __name__, url_prefix='/content')


@module.route('/category-list', methods=['GET'])
# @control_allowed_action(permission=UserPermission.content_category_list)
def category_list():
    res = ReturnData()

    data_list = ContentCategory.query \
        .join(ContentCategoryLanguage, ContentCategoryLanguage.content_category_id == ContentCategory.id) \
        .join(Language, Language.id == ContentCategoryLanguage.language_id) \
        .with_entities(ContentCategory.id,
                       ContentCategoryLanguage.title,
                       ContentCategoryLanguage.slug,
                       ContentCategory.status) \
        .filter(and_(ContentCategory.is_delete == False,
                     Language.main_language == True)) \
        .order_by(desc(ContentCategory.id))

    data_list = data_list.filter(or_(ContentCategoryLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/category-get', methods=['GET'])
# @control_allowed_action(permission=UserPermission.content_category_get)
def category_get():
    res = ReturnData()

    record_data = ContentCategory.query.filter(and_(ContentCategory.id == request.args.get("id"), ContentCategory.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/category-save', methods=['POST', 'PUT'])
@jsonschema.validate('content', 'category_save')
@control_allowed_action(permission=UserPermission.content_category_save)
def category_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = ContentCategory.query.filter(and_(ContentCategory.id == req.get("id"), ContentCategory.is_delete == False)).first()
    if not record:
        record = ContentCategory()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.main_category_id = None if req.get("main_category_id") == "" else req.get("main_category_id")
    record.status = req.get("status")

    db.session.add(record)
    db.session.flush()

    for language in req.get("languages"):
        language_record = ContentCategoryLanguage.query \
            .filter(and_(ContentCategoryLanguage.content_category_id == record.id,
                         ContentCategoryLanguage.language_id == language["language_id"],
                         ContentCategoryLanguage.is_delete == False)) \
            .first()

        if not language_record:
            language_record = ContentCategoryLanguage()

            language_record.created_date = datetime.now()
            language_record.created_by_id = g.user.id
        else:
            language_record.modified_date = datetime.now()
            language_record.modified_by_id = g.user.id

        language_record.content_category_id = record.id
        language_record.language_id = language["language_id"]
        language_record.title = language["title"]
        language_record.description = language["description"]
        language_record.image_url = language["image_url"]
        language_record.mobile_image_url = language["mobile_image_url"]
        language_record.h2_title = language["h2_title"]
        language_record.h3_title = language["h3_title"]
        language_record.meta_title = language["meta_title"]
        language_record.meta_description = language["meta_description"]
        language_record.meta_keywords = language["meta_keywords"]

        if language.get("imageBase64"):
            image_url = base64_file_create(file=language.get("imageBase64"), path="/content/category")
            language_record.image_url = image_url

        if language.get("mobileImageBase64"):
            image_url = base64_file_create(file=language.get("mobileImageBase64"), path="/content/category/mobile")
            language_record.mobile_image_url = image_url

        db.session.add(language_record)

    db.session.commit()

    SlugHelper.content_category_slug(id=record.id)

    set_redis()

    res.data = record.id
    return res.serialize()


@module.route('/category-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.content_category_delete)
def category_delete():
    res = ReturnData()
    req = request.args

    record = ContentCategory.query.filter(and_(ContentCategory.id == req.get("id"), ContentCategory.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        languages = ContentCategoryLanguage.query.filter(and_(ContentCategoryLanguage.is_delete == False, ContentCategoryLanguage.content_category_id == req.get("id"))).all()
        for language in languages:
            language.is_delete = True
            language.deleted_date = datetime.now()
            language.deleted_by_id = g.user.id
            db.session.add(language)

        images = ContentCategoryImage.query.filter(and_(ContentCategoryImage.is_delete == False, ContentCategoryImage.content_category_id == req.get("id"))).all()
        for image in images:
            image.is_delete = True
            image.deleted_date = datetime.now()
            image.deleted_by_id = g.user.id
            db.session.add(image)

        db.session.commit()

        set_redis()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()


@module.route('/category-image-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.content_category_image_list)
def category_image_list():
    res = ReturnData()
    req = request.args

    data_list = ContentCategoryImage.query \
        .join(Language, Language.id == ContentCategoryImage.language_id) \
        .with_entities(ContentCategoryImage.id,
                       ContentCategoryImage.image_type,
                       ContentCategoryImage.order_number,
                       ContentCategoryImage.title,
                       ContentCategoryImage.image_url,
                       ContentCategoryImage.external_video_type,
                       ContentCategoryImage.status) \
        .filter(and_(ContentCategoryImage.is_delete == False,
                     Language.main_language == True,
                     ContentCategoryImage.content_category_id == req.get("id"))) \
        .order_by(desc(ContentCategoryImage.id))

    data_list = data_list.filter(or_(ContentCategoryImage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/category-image-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.content_category_image_get)
def category_image_get():
    res = ReturnData()

    record_data = ContentCategoryImage.query.filter(and_(ContentCategoryImage.id == request.args.get("id"), ContentCategoryImage.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/category-image-save', methods=['POST'])
@control_allowed_action(permission=UserPermission.content_category_image_save)
def category_image_save():
    res = ReturnData()

    index = 0
    for file in request.files:
        media_path = MediaHelper().save(media_path="/content/category/images", media_type=MediaType.file, media_name=request.files.get(file).filename, media_file=request.files.get(file))

        record = ContentCategoryImage()
        record.created_date = datetime.now()
        record.created_by_id = g.user.id
        record.content_category_id = request.form.get("content_category_id")
        record.language_id = request.form.get("language_id")
        record.image_type = ImageType.image
        record.order_number = index
        record.title = request.files.get(file).filename
        record.image_url = media_path
        record.mobile_image_url = media_path
        record.status = RecordStatus.active

        db.session.add(record)
        db.session.commit()
        index = index + 1

    set_redis()

    res.data = True
    return res.serialize()


@module.route('/category-image-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.content_category_image_delete)
def category_image_delete():
    res = ReturnData()
    req = request.args

    record = ContentCategoryImage.query.filter(and_(ContentCategoryImage.id == req.get("id"), ContentCategoryImage.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        db.session.commit()

        set_redis()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()


@module.route('/content-list', methods=['GET'])
# @control_allowed_action(permission=UserPermission.content_content_list)
def content_list():
    res = ReturnData()
    category_id = request.args.get("category_id")

    contents_filter = []
    if category_id and category_id != '':
        categories = ContentCategories.query.filter(and_(ContentCategories.content_category_id == int(category_id), ContentCategories.is_delete == False)).all()
        for category in categories:
            contents_filter.append(category.content_id)

    content_language = aliased(Language)

    data_list = Content.query \
        .join(ContentLanguage, ContentLanguage.content_id == Content.id) \
        .join(content_language, content_language.id == ContentLanguage.language_id) \
        .with_entities(Content.id,
                       ContentLanguage.title,
                       ContentLanguage.slug,
                       Content.status) \
        .filter(and_(Content.is_delete == False,
                     content_language.main_language == True)) \
        .order_by(desc(Content.id))

    if contents_filter and len(contents_filter):
        data_list = data_list.filter(Content.id.in_(contents_filter))

    data_list = data_list.filter(or_(ContentLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        datas = dict(zip([d for d in row._fields], [i for i in row]))
        titles = ''
        categories = ContentCategories.query.filter(and_(ContentCategories.content_id == int(datas["id"]), ContentCategories.is_delete == False)).all()
        for category in categories:
            data_cat = ContentCategory.query \
                .join(ContentCategoryLanguage, ContentCategoryLanguage.content_category_id == ContentCategory.id) \
                .join(Language, Language.id == ContentCategoryLanguage.language_id) \
                .with_entities(ContentCategoryLanguage.title) \
                .filter(and_(ContentCategory.is_delete == False,
                             Language.main_language == True,
                             ContentCategory.id == category.content_category_id)).first()

            if data_cat and data_cat.title:
                titles += ', ' + data_cat.title

        datas["category_title"] = titles[2:]
        result_data_list.append(datas)

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/content-group', methods=['GET'])
def content_group():
    res = ReturnData()
    category_id = request.args.get("category_id")
    category_id = category_id.split(',')

    contents_filter = []
    if category_id and category_id != '':
        categories = ContentCategories.query.filter(and_(ContentCategories.content_category_id.in_(category_id), ContentCategories.is_delete == False)).all()
        for category in categories:
            contents_filter.append(category.content_id)

    content_language = aliased(Language)

    data_list = Content.query \
        .join(ContentLanguage, ContentLanguage.content_id == Content.id) \
        .join(content_language, content_language.id == ContentLanguage.language_id) \
        .with_entities(Content.id,
                       Content.content_date,
                       ContentLanguage.title,
                       ContentLanguage.sub_title,
                       ContentLanguage.slug,
                       ContentLanguage.short_description,
                       ContentLanguage.image_url,
                       Content.status) \
        .filter(and_(Content.is_delete == False,
                     Content.status == True,
                     content_language.main_language == True)) \
        .order_by(Content.id)

    if contents_filter and len(contents_filter):
        data_list = data_list.filter(Content.id.in_(contents_filter))

    data_list = data_list.filter(or_(ContentLanguage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        datas = dict(zip([d for d in row._fields], [i for i in row]))
        titles = ''
        categories = ContentCategories.query.filter(and_(ContentCategories.content_id == int(datas["id"]), ContentCategories.is_delete == False)).all()
        for category in categories:
            data_cat = ContentCategory.query \
                .join(ContentCategoryLanguage, ContentCategoryLanguage.content_category_id == ContentCategory.id) \
                .join(Language, Language.id == ContentCategoryLanguage.language_id) \
                .with_entities(ContentCategoryLanguage.title, ContentCategory.id) \
                .filter(and_(ContentCategory.is_delete == False,
                             Language.main_language == True,
                             ContentCategory.id == category.content_category_id)).first()

            if data_cat and data_cat.title:
                titles += ', ' + data_cat.title

        datas["category_title"] = titles[2:]
        datas["category_id"] = data_cat.id
        result_data_list.append(datas)

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/content-get', methods=['GET'])
# @control_allowed_action(permission=UserPermission.content_content_get)
def content_get():
    res = ReturnData()

    record_data = Content.query.filter(and_(Content.id == request.args.get("id"), Content.is_delete == False)).first()
    if record_data:
        res.data = record_data
        categories = []
        for category in record_data.categories:
            categories.append(category.content_category_id)

        res.data.categories_list = categories
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/content-save', methods=['POST', 'PUT'])
@jsonschema.validate('content', 'content_save')
@control_allowed_action(permission=UserPermission.content_content_save)
def content_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = Content.query.filter(and_(Content.id == req.get("id"), Content.is_delete == False)).first()
    if not record:
        record = Content()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.status = req.get("status")
    record.members_only = req.get("members_only")
    record.content_date = req.get("content_date")

    db.session.add(record)
    db.session.flush()

    for language in req.get("languages"):
        language_record = ContentLanguage.query \
            .filter(and_(ContentLanguage.content_id == record.id,
                         ContentLanguage.language_id == language["language_id"],
                         ContentLanguage.is_delete == False)) \
            .first()

        if not language_record:
            language_record = ContentLanguage()

            language_record.created_date = datetime.now()
            language_record.created_by_id = g.user.id
        else:
            language_record.modified_date = datetime.now()
            language_record.modified_by_id = g.user.id

        language_record.content_id = record.id
        language_record.language_id = language["language_id"]
        language_record.title = language["title"]
        language_record.sub_title = language["sub_title"]
        language_record.short_description = language["short_description"]
        language_record.description = language["description"]
        language_record.image_url = language["image_url"]
        language_record.mobile_image_url = language["mobile_image_url"]
        language_record.h2_title = language["h2_title"]
        language_record.h3_title = language["h3_title"]
        language_record.meta_title = language["meta_title"]
        language_record.meta_description = language["meta_description"]
        language_record.meta_keywords = language["meta_keywords"]

        if language.get("imageBase64"):
            image_url = base64_file_create(file=language.get("imageBase64"), path="/content")
            language_record.image_url = image_url

        if language.get("mobileImageBase64"):
            image_url = base64_file_create(file=language.get("mobileImageBase64"), path="/content/mobile")
            language_record.mobile_image_url = image_url

        db.session.add(language_record)

    ContentCategories.query.filter(ContentCategories.content_id == record.id).delete()
    for category in req.get("categories"):
        category_record = ContentCategories()
        category_record.created_date = datetime.now()
        category_record.created_by_id = g.user.id
        category_record.content_id = record.id
        category_record.content_category_id = category

        db.session.add(category_record)

    db.session.commit()

    SlugHelper.content_content_slug(id=record.id)

    set_redis()

    res.data = record.id
    return res.serialize()


@module.route('/content-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.content_content_delete)
def content_delete():
    res = ReturnData()
    req = request.args

    record = Content.query.filter(and_(Content.id == req.get("id"), Content.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        languages = ContentLanguage.query.filter(and_(ContentLanguage.is_delete == False, ContentLanguage.content_id == req.get("id"))).all()
        for language in languages:
            language.is_delete = True
            language.deleted_date = datetime.now()
            language.deleted_by_id = g.user.id
            db.session.add(language)

        images = ContentImage.query.filter(and_(ContentImage.is_delete == False, ContentImage.content_id == req.get("id"))).all()
        for image in images:
            image.is_delete = True
            image.deleted_date = datetime.now()
            image.deleted_by_id = g.user.id
            db.session.add(image)

        categories = ContentCategories.query.filter(and_(ContentCategories.is_delete == False, ContentCategories.content_id == req.get("id"))).all()
        for category in categories:
            category.is_delete = True
            category.deleted_date = datetime.now()
            category.deleted_by_id = g.user.id
            db.session.add(category)

        db.session.commit()

        set_redis()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()


@module.route('/content-image-list', methods=['GET'])
# @control_allowed_action(permission=UserPermission.content_content_image_list)
def content_image_list():
    res = ReturnData()
    req = request.args

    data_list = ContentImage.query \
        .join(Language, Language.id == ContentImage.language_id) \
        .with_entities(ContentImage.id,
                       ContentImage.image_type,
                       ContentImage.order_number,
                       ContentImage.title,
                       ContentImage.image_url,
                       ContentImage.external_video_type,
                       ContentImage.status) \
        .filter(and_(ContentImage.is_delete == False,
                     Language.main_language == True,
                     ContentImage.content_id == req.get("id"))) \
        .order_by(desc(ContentImage.id))

    data_list = data_list.filter(or_(ContentImage.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/content-image-get', methods=['GET'])
# @control_allowed_action(permission=UserPermission.content_content_image_get)
def content_image_get():
    res = ReturnData()

    record_data = ContentImage.query.filter(and_(ContentImage.id == request.args.get("id"), ContentImage.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/content-image-save', methods=['POST'])
@control_allowed_action(permission=UserPermission.content_content_image_save)
def content_image_save():
    res = ReturnData()

    index = 0
    for file in request.files:
        media_path = MediaHelper().save(media_path="/content/content/images", media_type=MediaType.file, media_name=request.files.get(file).filename, media_file=request.files.get(file))

        record = ContentImage()
        record.created_date = datetime.now()
        record.created_by_id = g.user.id
        record.content_id = request.form.get("content_id")
        record.language_id = request.form.get("language_id")
        record.image_type = ImageType.image
        record.order_number = index
        record.title = request.files.get(file).filename
        record.image_url = media_path
        record.mobile_image_url = media_path
        record.status = RecordStatus.active

        db.session.add(record)
        db.session.commit()
        index = index + 1

    set_redis()

    res.data = True
    return res.serialize()


@module.route('/content-image-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.content_content_image_delete)
def content_image_delete():
    res = ReturnData()
    req = request.args

    record = ContentImage.query.filter(and_(ContentImage.id == req.get("id"), ContentImage.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        db.session.commit()

        set_redis()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()
