from app import db
from app.db_models.base import Base
from app.helpers.models import SlugType


class Slug(Base):
    __tablename__ = 'slug'

    slug_key = db.Column(db.String(500), nullable=False, unique=True)
    slug_view = db.Column(db.String(250), nullable=False)
    slug_type = db.Column(db.Integer, nullable=False, default=SlugType.content_category)
    slug_type_id = db.Column(db.Integer, nullable=True)

    def __init__(self, slug_key, slug_view, slug_type, slug_type_id=None, created_by_id=1):
        self.slug_key = slug_key
        self.slug_view = slug_view
        self.slug_type = slug_type
        self.slug_type_id = slug_type_id
        self.created_by_id = created_by_id

    def __repr__(self):
        return '<Slug %r>' % self.id
