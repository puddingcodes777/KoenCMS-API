from app import db
from app.db_models.base import Base
from app.helpers.models import RecordStatus, RedirectionCode
from sqlalchemy import ForeignKey


class Settings(Base):
    __tablename__ = 'settings'

    website_title = db.Column(db.String(120), nullable=False)
    head_codes = db.Column(db.String(1000), nullable=True)
    body_codes = db.Column(db.String(1000), nullable=True)
    head_content = db.Column(db.Text(4294967295), nullable=True)
    footer_content = db.Column(db.Text(4294967295), nullable=True)

    facebook_url = db.Column(db.String(250), nullable=True)
    twitter_url = db.Column(db.String(250), nullable=True)
    instagram_url = db.Column(db.String(250), nullable=True)

    def __repr__(self):
        return '<Settings %r>' % self.id


class Redirection(Base):
    __tablename__ = 'redirection'

    from_url = db.Column(db.String(250), nullable=False)
    to_url = db.Column(db.String(250), nullable=False)
    redirection_code = db.Column(db.Integer, nullable=False, default=RedirectionCode.moved_permanently)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<Redirection %r>' % self.id
