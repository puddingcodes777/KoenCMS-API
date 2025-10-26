from app import db
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from app.helpers.models import RecordStatus, MediaType
from sqlalchemy.orm import relationship


class MediaLabel(Base):
    __tablename__ = 'media_label'

    title = db.Column(db.String(120), nullable=False)
    color_code = db.Column(db.String(50), nullable=True)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<MediaLabel %r>' % self.id


class Media(Base):
    __tablename__ = 'media'

    parent_id = db.Column(db.Integer, ForeignKey('media.id'), nullable=True)
    media_type = db.Column(db.Integer, nullable=False, default=MediaType.folder)
    media_name = db.Column(db.String(120), nullable=False)
    media_path = db.Column(db.String(250), nullable=True)
    media_size = db.Column(db.String(150), nullable=True)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    labels = relationship("MediaLabels", backref="media")

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<Media %r>' % self.id


class MediaLabels(Base):
    __tablename__ = 'media_labels'

    media_id = db.Column(db.Integer, ForeignKey('media.id'), nullable=False)
    label_id = db.Column(db.Integer, ForeignKey('media_label.id'), nullable=False)

    def __repr__(self):
        return '<MediaLabels %r>' % self.id
