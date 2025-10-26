from app import db, configuration
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from app.helpers.models import RecordStatus
from sqlalchemy.ext.hybrid import hybrid_property


class Country(Base):
    __tablename__ = 'country'

    code = db.Column(db.String(10), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    phone_code = db.Column(db.String(10), nullable=False)
    flag = db.Column(db.String(500), nullable=True)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    @hybrid_property
    def flag_url(self):
        return configuration.API_URL + '/file' + self.flag

    def __repr__(self):
        return '<Country %r>' % self.id


class States(Base):
    __tablename__ = 'states'

    country_id = db.Column(db.Integer, ForeignKey('country.id'), nullable=False)
    code = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<States %r>' % self.id
