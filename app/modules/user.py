from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, desc, or_
from datetime import datetime
from app import db, jsonschema
from app.db_models.user import User, UserRole, UserPermissionType, UserRolePermission, UserAccessToken
from app.helpers.models import ReturnData, ErrorCode, UserPermission, RecordStatus
from app.helpers.decorators import control_allowed_action
from werkzeug.security import check_password_hash

module = Blueprint('user', __name__, url_prefix='/user')


@module.route('/role-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.user_role_list)
def role_list():
    res = ReturnData()

    data_list = UserRole.query \
        .with_entities(UserRole.id,
                       UserRole.name,
                       UserRole.status) \
        .filter(UserRole.is_delete == False) \
        .order_by(desc(UserRole.id))

    data_list = data_list.filter(or_(UserRole.name.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/role-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.user_role_get)
def role_get():
    res = ReturnData()

    record_data = UserRole.query.filter(and_(UserRole.id == request.args.get("id"), UserRole.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/role-save', methods=['POST', 'PUT'])
@jsonschema.validate('user', 'role_save')
@control_allowed_action(permission=UserPermission.user_role_save)
def role_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = UserRole.query.filter(and_(UserRole.id == req.get("id"), UserRole.is_delete == False)).first()
    if not record:
        record = UserRole()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.name = req.get("name")
    record.status = req.get("status")

    db.session.add(record)
    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/role-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.user_role_delete)
def role_delete():
    res = ReturnData()
    req = request.args

    record = UserRole.query.filter(and_(UserRole.id == req.get("id"), UserRole.is_delete == False)).first()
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


@module.route('/role-permission-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.user_role_permission)
def role_permission_list():
    res = ReturnData()

    data_list = UserRolePermission.query \
        .with_entities(UserRolePermission.id,
                       UserRolePermission.user_role_id,
                       UserRolePermission.permission_type,
                       UserRolePermission.permission_value) \
        .filter(UserRolePermission.is_delete == False) \
        .order_by(UserRolePermission.id)

    data_list = data_list.all()

    result_data_list = []
    for row in data_list:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = len(data_list)
    return res.serialize()


@module.route('/role-permission-save', methods=['POST'])
@jsonschema.validate('user', 'role_permission_save')
@control_allowed_action(permission=UserPermission.user_role_permission)
def role_permission_save():
    res = ReturnData()
    req = request.get_json(request.data)

    UserRolePermission.query.delete()
    for permission in req:
        role_permission = UserRolePermission()
        role_permission.created_by_id = 1
        role_permission.created_date = datetime.now()
        role_permission.user_role_id = permission["user_role_id"]
        role_permission.permission_type = permission["permission_type"]
        role_permission.permission_value = permission["permission_value"]
        role_permission.status = True
        db.session.add(role_permission)

    db.session.commit()

    res.data = True
    return res.serialize()


@module.route('/user-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.user_user_list)
def user_list():
    res = ReturnData()

    data_list = User.query \
        .join(UserRole, UserRole.id == User.user_role_id) \
        .with_entities(User.id,
                       User.name,
                       User.lastname,
                       User.email,
                       User.phone,
                       User.title,
                       User.image_url,
                       UserRole.name.label("role_name"),
                       User.status) \
        .filter(User.is_delete == False) \
        .order_by(desc(User.id))

    data_list = data_list.filter(or_(User.name.like(g.page_search),
                                     User.lastname.like(g.page_search),
                                     User.email.like(g.page_search),
                                     User.phone.like(g.page_search),
                                     User.title.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        row_data = dict(zip([d for d in row._fields], [i for i in row]))
        row_data["avatar_name"] = (row_data["name"][0:1] + row_data["lastname"][0:1]).upper()
        result_data_list.append(row_data)

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/user-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.user_user_get)
def user_get():
    res = ReturnData()
    record_id = request.args.get("id") if request.args.get("id") else g.user.id

    record_data = User.query.filter(and_(User.id == record_id, User.is_delete == False)).first()
    if record_data:
        res.data = record_data
        res.data.avatar_name = record_data.name[0:1] + record_data.lastname[0:1]
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True, fields=["password_hash", "password", "verify_password"])


@module.route('/user-save', methods=['POST', 'PUT'])
@jsonschema.validate('user', 'user_save')
@control_allowed_action(permission=UserPermission.user_user_save)
def user_save():
    res = ReturnData()
    req = request.get_json(request.data)

    record = User.query.filter(and_(User.id == req.get("id"), User.is_delete == False)).first()
    if not record:
        record = User()

        record.created_date = datetime.now()
        record.created_by_id = g.user.id

        record.email = req.get("email")
        record.password = req.get("password")
    else:
        record.modified_date = datetime.now()
        record.modified_by_id = g.user.id

    record.email = req.get("email")
    record.name = req.get("name")
    record.lastname = req.get("lastname")
    record.phone = req.get("phone")
    record.title = req.get("title")
    record.image_url = req.get("image_url")
    record.user_role_id = req.get("user_role_id")
    record.status = req.get("status")

    db.session.add(record)
    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/user-delete', methods=['DELETE'])
@control_allowed_action(permission=UserPermission.user_user_delete)
def user_delete():
    res = ReturnData()
    req = request.args

    record = User.query.filter(and_(User.id == req.get("id"), User.is_delete == False)).first()
    if record:
        record.is_delete = True
        record.deleted_date = datetime.now()
        record.deleted_by_id = g.user.id
        db.session.add(record)

        tokens = UserAccessToken.query.filter(and_(UserAccessToken.is_delete == False, UserAccessToken.user_id == req.get("id"))).all()
        for token in tokens:
            token.is_delete = True
            token.deleted_date = datetime.now()
            token.deleted_by_id = g.user.id
            db.session.add(token)

        db.session.commit()

        res.data = True
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize()


@module.route('/user-permission-type-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.user_role_permission)
def user_permission_type_list():
    res = ReturnData()

    data_list = UserPermissionType.query \
        .with_entities(UserPermissionType.id,
                       UserPermissionType.permission_type,
                       UserPermissionType.group,
                       UserPermissionType.name) \
        .filter(UserPermissionType.is_delete == False) \
        .order_by(UserPermissionType.permission_type)

    data_list = data_list.all()

    result_data_list = []
    for row in data_list:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = len(data_list)
    return res.serialize()


@module.route('/change-password', methods=['POST'])
@jsonschema.validate('user', 'change_password')
@control_allowed_action(permission=UserPermission.none)
def change_password():
    res = ReturnData()
    req = request.get_json(request.data)

    if req.get("new_password") == req.get("new_password_confirm"):
        record = User.query.filter(and_(User.id == g.user.id, User.status == RecordStatus.active, User.is_delete == False)).first()
        if record and check_password_hash(record.password_hash, req.get("current_password")):
            record.password = req.get("new_password")

            record.modified_date = datetime.now()
            record.modified_by_id = g.user.id

            db.session.add(record)
            db.session.commit()

            res.data = True
        else:
            res.data = False
            return res.serialize(HTTPStatus.INTERNAL_SERVER_ERROR, ErrorCode.invalid_current_password)
    else:
        res.data = False
        return res.serialize(HTTPStatus.INTERNAL_SERVER_ERROR, ErrorCode.validate_error)
    return res.serialize()
