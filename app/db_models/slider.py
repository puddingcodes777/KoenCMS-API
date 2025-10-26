from app import db
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from app.helpers.models import RecordStatus, LinkTarget, LinkType, SliderGroup, SliderType, ExternalVideoType
from sqlalchemy.orm import relationship


class Slider(Base):
    __tablename__ = 'slider'

    slider_group = db.Column(db.Integer, nullable=False, default=SliderGroup.main)
    slider_type = db.Column(db.Integer, nullable=False, default=SliderType.image)
    order_number = db.Column(db.Integer, nullable=False, default=1)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    link_target = db.Column(db.String(50), nullable=False, default=LinkTarget.parent)
    external_video_type = db.Column(db.Integer, nullable=True, default=ExternalVideoType.youtube)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    language_list = relationship("SliderLanguage", backref="slider")

    def __init__(self):
        self.link_target = LinkTarget.parent
        self.status = RecordStatus.active

    def __repr__(self):
        return '<Slider %r>' % self.id


class SliderLanguage(Base):
    __tablename__ = 'slider_language'

    slider_id = db.Column(db.Integer, ForeignKey('slider.id'), nullable=False)
    language_id = db.Column(db.Integer, ForeignKey('language.id'), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(120), nullable=False)
    link_type = db.Column(db.Integer, nullable=False, default=LinkType.content_category)
    link = db.Column(db.String(250), nullable=False)
    image_url = db.Column(db.String(250), nullable=True)
    mobile_image_url = db.Column(db.String(250), nullable=True)

    def __init__(self):
        self.link_type = LinkType.content_category

    def __repr__(self):
        return '<SliderLanguage %r>' % self.id
