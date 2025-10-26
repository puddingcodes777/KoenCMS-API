from http import HTTPStatus
from flask import Blueprint, request, g
from sqlalchemy import and_, desc, or_, asc
from app.db_models.address import Country, States
from app.helpers.models import ReturnData, ErrorCode, UserPermission
from app.helpers.decorators import control_allowed_action

module = Blueprint('address', __name__, url_prefix='/address')


@module.route('/country-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.address_country_list)
def country_list():
    res = ReturnData()

    data_list = Country.query \
        .with_entities(Country.id,
                       Country.code,
                       Country.name,
                       Country.phone_code,
                       Country.flag,
                       Country.flag_url,
                       Country.status) \
        .filter(Country.is_delete == False) \
        .order_by(asc(Country.id))

    data_list = data_list.filter(or_(Country.code.like(g.page_search),
                                     Country.name.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/country-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.address_country_get)
def country_get():
    res = ReturnData()

    record_data = Country.query.filter(and_(Country.id == request.args.get("id"), Country.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)


@module.route('/states-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.address_states_list)
def states_list():
    res = ReturnData()

    data_list = States.query \
        .join(Country, Country.id == States.country_id) \
        .with_entities(States.id,
                       States.code,
                       States.name,
                       Country.name.label("country_name"),
                       States.status) \
        .filter(States.is_delete == False)

    data_list = data_list.filter(or_(States.name.like(g.page_search),
                                     Country.name.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/states-get', methods=['GET'])
@control_allowed_action(permission=UserPermission.address_states_get)
def states_get():
    res = ReturnData()

    record_data = States.query.filter(and_(States.id == request.args.get("id"), States.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)
