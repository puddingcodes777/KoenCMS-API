from app import db
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship


class FormGetStarted(Base):
    __tablename__ = 'form_get_started'

    first_name = db.Column(db.String(200), nullable=False)
    last_name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(250), nullable=True)
    address = db.Column(db.String(500), nullable=True)
    referral = db.Column(db.String(250), nullable=True)
    services = db.Column(db.String(1000), nullable=True)
    consultation_person = db.Column(db.String(250), nullable=True)
    design_choice = db.Column(db.String(200), nullable=True)
    project_start = db.Column(db.String(200), nullable=True)
    construction_budget = db.Column(db.String(200), nullable=True)
    basement_status = db.Column(db.String(200), nullable=True)
    home_style = db.Column(db.String(1000), nullable=True)
    home_style_other = db.Column(db.String(1000), nullable=True)
    home_age = db.Column(db.String(100), nullable=True)
    sq_ft = db.Column(db.String(100), nullable=True)
    sq_ft_basement = db.Column(db.String(100), nullable=True)
    hoa_status = db.Column(db.String(200), nullable=True)
    water_service = db.Column(db.String(200), nullable=True)
    sewer_service = db.Column(db.String(200), nullable=True)
    gas_service = db.Column(db.String(200), nullable=True)
    second_egress = db.Column(db.String(200), nullable=True)
    schedule_details = db.Column(db.String(1000), nullable=True)

    design_services = relationship("FormGetStartedDesignServices", backref="form_get_started")
    wish_list = relationship("FormGetStartedWishList", backref="form_get_started")

    def __init__(self):
        pass

    def __repr__(self):
        return '<FormGetStarted %r>' % self.id


class FormGetStartedDesignServices(Base):
    __tablename__ = 'form_get_started_design_services'

    form_get_started_id = db.Column(db.Integer, ForeignKey('form_get_started.id'), nullable=False)
    description = db.Column(db.String(500), nullable=False)

    def __repr__(self):
        return '<FormGetStartedDesignServices %r>' % self.id


class FormGetStartedWishList(Base):
    __tablename__ = 'form_get_started_wish_list'

    form_get_started_id = db.Column(db.Integer, ForeignKey('form_get_started.id'), nullable=False)
    description = db.Column(db.String(500), nullable=False)

    def __repr__(self):
        return '<FormGetStartedWishList %r>' % self.id
