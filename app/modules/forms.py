from flask import Blueprint, request, g
from datetime import datetime
from http import HTTPStatus
from app import db, jsonschema
from sqlalchemy import and_, desc, or_
from app.db_models.forms import FormGetStarted, FormGetStartedDesignServices, FormGetStartedWishList
from app.helpers.models import ReturnData, ErrorCode, UserPermission
from app.helpers.decorators import control_allowed_action

module = Blueprint('forms', __name__, url_prefix='/forms')


@module.route('/get-started', methods=['POST'])
@jsonschema.validate('forms', 'get_started')
@control_allowed_action(permission=UserPermission.none)
def get_started():
    res = ReturnData()
    req = request.get_json(request.data)

    record = FormGetStarted()
    record.created_date = datetime.now()
    record.created_by_id = 1

    record.first_name = req.get("first_name")
    record.last_name = req.get("last_name")
    record.phone = req.get("phone")
    record.email = req.get("email")
    record.state = req.get("state")
    record.address = req.get("address")
    record.referral = req.get("referral")
    record.services = req.get("services")
    record.consultation_person = req.get("consultation_person")
    record.design_choice = req.get("design_choice")
    record.project_start = req.get("project_start")
    record.construction_budget = req.get("construction_budget")
    record.basement_status = req.get("basement_status")
    record.home_style = req.get("home_style")
    record.home_style_other = req.get("home_style_other")
    record.home_age = req.get("home_age")
    record.sq_ft = req.get("sq_ft")
    record.sq_ft_basement = req.get("sq_ft_basement")
    record.hoa_status = req.get("hoa_status")
    record.water_service = req.get("water_service")
    record.sewer_service = req.get("sewer_service")
    record.gas_service = req.get("gas_service")
    record.second_egress = req.get("second_egress")
    record.schedule_details = req.get("schedule_details")

    db.session.add(record)
    db.session.flush()

    for service in req.get("design_services", []):
        if service:
            record_design_service = FormGetStartedDesignServices()
            record_design_service.created_date = datetime.now()
            record_design_service.created_by_id = 1
            record_design_service.form_get_started_id = record.id
            record_design_service.description = service
            db.session.add(record_design_service)

    for service in req.get("wish_list", []):
        if service:
            record_design_service = FormGetStartedWishList()
            record_design_service.created_date = datetime.now()
            record_design_service.created_by_id = 1
            record_design_service.form_get_started_id = record.id
            record_design_service.description = service
            db.session.add(record_design_service)

    db.session.commit()

    res.data = record.id
    return res.serialize()


@module.route('/get-started-list', methods=['GET'])
@control_allowed_action(permission=UserPermission.none)
def get_started_list():
    res = ReturnData()

    data_list = FormGetStarted.query \
        .with_entities(FormGetStarted.id,
                       FormGetStarted.created_date,
                       FormGetStarted.first_name,
                       FormGetStarted.last_name,
                       FormGetStarted.phone,
                       FormGetStarted.email,
                       FormGetStarted.state) \
        .filter(and_(FormGetStarted.is_delete == False)) \
        .order_by(desc(FormGetStarted.id))

    data_list = data_list.filter(or_(FormGetStarted.first_name.like(g.page_search),
                                     FormGetStarted.last_name.like(g.page_search)))

    data_list = data_list.paginate(page=g.page_number, per_page=g.page_length)

    result_data_list = []
    for row in data_list.items:
        result_data_list.append(dict(zip([d for d in row._fields], [i for i in row])))

    res.data = result_data_list
    res.total_count = data_list.total
    return res.serialize()


@module.route('/get-started-by-id', methods=['GET'])
@control_allowed_action(permission=UserPermission.language_get)
def get_started_by_id():
    res = ReturnData()

    record_data = FormGetStarted.query.filter(and_(FormGetStarted.id == request.args.get("id"), FormGetStarted.is_delete == False)).first()
    if record_data:
        res.data = record_data
    else:
        return res.serialize(HTTPStatus.NOT_FOUND, ErrorCode.no_records_found)

    return res.serialize(child=True)
