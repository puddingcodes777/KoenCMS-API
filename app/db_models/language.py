from app import db
from app.db_models.base import Base
from app.helpers.models import RecordStatus


class Language(Base):
    __tablename__ = 'language'

    order_number = db.Column(db.Integer, nullable=False)
    code = db.Column(db.String(10), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    image_url = db.Column(db.String(250), nullable=True)
    main_language = db.Column(db.Boolean, nullable=False, default=False)
    panel_status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)
    website_status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.panel_status = RecordStatus.active
        self.website_status = RecordStatus.active

    def __repr__(self):
        return '<Language %r>' % self.id
