import os
import shutil
from http import HTTPStatus
from flask import Blueprint, request, g, send_from_directory
from sqlalchemy import and_, or_, desc
from datetime import datetime
from app import db, jsonschema
from app.helpers.media_helper import MediaHelper
from config import configuration
from app.db_models.media import Media, MediaLabel, MediaLabels
from app.helpers.models import ReturnData, ErrorCode, UserPermission, MediaType, RecordStatus
from app.helpers.decorators import control_allowed_action

module = Blueprint('media', __name__, url_prefix='/media')


@module.route('/label-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.media_label_list)
def label_list():
    res = ReturnData()

    data_list = MediaLabel.query \
        .with_entities(MediaLabel.id,
                       MediaLabel.title,
                       MediaLabel.color_code,
                       MediaLabel.status) \
        .filter(MediaLabel.is_delete == False) \
        .order_by(MediaLabel.id)

    data_list = data_list.filter(or_(MediaLabel.title.like(g.page_search)))
    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/label-save', methods=['POST'])
@jsonschema.validate('media', 'label_save')
@control_allowed_action(permission=UserPermission.media_label_save)
def label_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = MediaLabel.query.filter(and_(MediaLabel.id == req.get("id"), MediaLabel.is_delete == False)).first()
    if not record:
        record = MediaLabel()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.title = req.get("title")
    record.color_code = req.get("color_code")

    db.session.add(record)
    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/label-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.media_label_delete)
def label_delete():
    res = ReturnData()
    req = request.args

    record = MediaLabel.query.filter(and_(MediaLabel.id == req.get("id"), MediaLabel.is_delete == False)).first()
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


@module.route('/save', methods=['POST'])
@control_allowed_action(permission=UserPermission.media_save)
def save():
    res = ReturnData()
    req = request.form
    if request.files:
        for file in request.files:
            res.data = MediaHelper().save(media_path=req.get("media_path"),
                                          media_type=req.get("media_type"),
                                          media_name=req.get("media_name"),
                                          media_file=request.files.get(file))
    return res.serialize()


@module.route('/delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.media_delete)
def delete():
    res = ReturnData()
    req = request.args

    record = Media.query.filter(and_(Media.id == req.get("id"), Media.is_delete == False)).first()
    if record:
        if record.status == RecordStatus.passive:
            return res.serialize(HTTPStatus.BAD_REQUEST, ErrorCode.error)

        if record.media_type == MediaType.folder:
            shutil.rmtree(configuration.UPLOAD_FOLDER + record.media_path[1:], ignore_errors=True)
        else:
            os.remove(configuration.UPLOAD_FOLDER + record.media_path[1:])

        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id

        db.session.add(record)
        db.session.commit()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()


@module.route('/media-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.media_list)
def media_list():
    res = ReturnData()

    parent_path = request.args.get("parent_path")
    label_id = request.args.get("label_id")

    data_list = Media.query \
        .with_entities(Media.id,
                       Media.created_date,
                       Media.parent_id,
                       Media.media_type,
                       Media.media_name,
                       Media.media_path,
                       Media.media_size) \
        .filter(Media.is_delete == False) \
        .order_by(desc(Media.id))

    data_list = data_list.filter(or_(Media.media_name.like(g.page_search)))
    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        datas = dict(zip([d for d in row._fields], [i for i in row]))

        label = MediaLabels.query \
            .join(MediaLabel, MediaLabel.id == MediaLabels.label_id) \
            .with_entities(MediaLabel.title,
                           MediaLabel.color_code,
                           MediaLabel.id) \
            .filter(and_(MediaLabels.is_delete == False,
                         MediaLabel.is_delete == False,
                         MediaLabels.media_id == datas["id"])).first()

        datas["label_id"] = label.id if label else 0
        datas["label_title"] = label.title if label else None
        datas["label_color"] = label.color_code if label else None
        result_data_list.append(datas)

    result_data_list = sorted(result_data_list, key=lambda d: d['media_type'])

    tree_data_list = []
    for media in (item for item in result_data_list if not item.get("parent_id")):
        if media.get("media_type") == MediaType.folder:
            media_node = {
                "id": media.get("id"),
                "text": media.get("media_name"),
                "type": 'folder' if media["media_type"] == MediaType.folder else 'jpg',
                "data": media.get("media_path"),
                "children": media_child_append(child=media, data_list=result_data_list)
            }
            tree_data_list.append(media_node)
        else:
            tree_data_list.append({"text": media.get("media_name"), "type": 'jpg', "data": media.get("media_path"), "children": []})

    if label_id and label_id != 'null':
        result_data_list = [item for item in result_data_list if int(item.get("label_id")) == int(label_id)]
    else:
        if parent_path and parent_path != '/':
            record_parent = Media.query.filter(and_(Media.media_path == parent_path, Media.is_delete == False)).first()
            result_data_list = [item for item in result_data_list if item.get("parent_id") == record_parent.id]
        elif parent_path == '/':
            result_data_list = [item for item in result_data_list if not item.get("parent_id")]

    result_data_list = sorted(result_data_list, key=lambda d: d['id'], reverse=True)

    res.data = {"data_list": result_data_list, "tree_list": tree_data_list}
    res.total_count = data_list.total
    return res.serialize()


def media_child_append(child, data_list):
    children_data = []
    for media in [item for item in data_list if item.get("parent_id") == child.get("id")]:
        children_data.append(
            {
                "id": media["id"],
                "text": media["media_name"],
                "type": 'folder' if media["media_type"] == MediaType.folder else 'jpg',
                "data": media["media_path"],
                "children": media_child_append(child=media, data_list=data_list) if media["media_type"] == MediaType.folder else []
            })

    return children_data


@module.route('/label-assign', methods=['POST'])
@jsonschema.validate('media', 'label_assign')
@control_allowed_action(permission=UserPermission.language_save)
def label_assign():
    res = ReturnData()
    req = request.get_json(request.data)

    record = MediaLabels.query.filter(and_(MediaLabels.media_id == req.get("media_id"), MediaLabels.is_delete == False)).first()
    if not record:
        record = MediaLabels()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.media_id = req.get("media_id")
    record.label_id = req.get("label_id")

    db.session.add(record)
    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/image-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.media_list)
def image_list():
    res = ReturnData()

    data_list = Media.query \
        .with_entities(Media.id,
                       Media.created_date,
                       Media.media_type,
                       Media.media_name,
                       Media.media_path,
                       Media.media_size) \
        .filter(and_(Media.is_delete == False,
                     Media.media_type == MediaType.file)) \
        .order_by(Media.id)

    data_list = data_list.filter(or_(Media.media_name.like(g.page_search)))
    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        datas = dict(zip([d for d in row._fields], [i for i in row]))
        result_data_list.append(datas)

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/img/')
@module.route('/img/<path:img_path>')
def get_image(img_path=None):
    if img_path:
        return send_from_directory(configuration.UPLOAD_FOLDER, img_path)
    else:
        return ""
