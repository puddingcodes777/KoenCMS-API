from app import db
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from app.helpers.models import RecordStatus, ImageType, ExternalVideoType
from sqlalchemy.orm import relationship


class ContentCategory(Base):
    __tablename__ = 'content_category'

    main_category_id = db.Column(db.Integer, ForeignKey('content_category.id'), nullable=True)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    language_list = relationship("ContentCategoryLanguage", backref="content_category")

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<ContentCategory %r>' % self.id


class ContentCategoryLanguage(Base):
    __tablename__ = 'content_category_language'

    content_category_id = db.Column(db.Integer, ForeignKey('content_category.id'), nullable=False)
    language_id = db.Column(db.Integer, ForeignKey('language.id'), nullable=False)
    title = db.Column(db.String(250), nullable=False)
    description = db.Column(db.String(500))
    image_url = db.Column(db.String(250), nullable=True)
    mobile_image_url = db.Column(db.String(250), nullable=True)
    h2_title = db.Column(db.String(250), nullable=True)
    h3_title = db.Column(db.String(250), nullable=True)
    meta_title = db.Column(db.String(250), nullable=True)
    meta_description = db.Column(db.String(250), nullable=True)
    meta_keywords = db.Column(db.String(250), nullable=True)
    slug = db.Column(db.String(500), nullable=True)

    def __repr__(self):
        return '<ContentCategoryLanguage %r>' % self.id


class ContentCategoryImage(Base):
    __tablename__ = 'content_category_image'

    content_category_id = db.Column(db.Integer, ForeignKey('content_category.id'), nullable=False)
    language_id = db.Column(db.Integer, ForeignKey('language.id'), nullable=False)
    image_type = db.Column(db.Integer, nullable=False, default=ImageType.image)
    order_number = db.Column(db.Integer, nullable=True, default=1)
    title = db.Column(db.String(250), nullable=True)
    image_url = db.Column(db.String(250), nullable=False)
    mobile_image_url = db.Column(db.String(250), nullable=True)
    external_video_type = db.Column(db.Integer, nullable=True, default=ExternalVideoType.youtube)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<ContentCategoryImage %r>' % self.id


class Content(Base):
    __tablename__ = 'content'

    members_only = db.Column(db.Boolean, nullable=False, default=False)
    content_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    language_list = relationship("ContentLanguage", backref="content")
    categories = relationship("ContentCategories", backref="content")

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<Content %r>' % self.id


class ContentCategories(Base):
    __tablename__ = 'content_categories'

    content_id = db.Column(db.Integer, ForeignKey('content.id'), nullable=False)
    content_category_id = db.Column(db.Integer, ForeignKey('content_category.id'), nullable=False)

    def __repr__(self):
        return '<ContentCategories %r>' % self.id


class ContentLanguage(Base):
    __tablename__ = 'content_language'

    content_id = db.Column(db.Integer, ForeignKey('content.id'), nullable=False)
    language_id = db.Column(db.Integer, ForeignKey('language.id'), nullable=False)
    title = db.Column(db.String(250), nullable=False)
    sub_title = db.Column(db.String(250), nullable=True)
    short_description = db.Column(db.String(500), nullable=True)
    description = db.Column(db.Text(4294967295), nullable=True)
    image_url = db.Column(db.String(250), nullable=True)
    mobile_image_url = db.Column(db.String(250), nullable=True)
    h2_title = db.Column(db.String(250), nullable=True)
    h3_title = db.Column(db.String(250), nullable=True)
    meta_title = db.Column(db.String(250), nullable=True)
    meta_description = db.Column(db.String(250), nullable=True)
    meta_keywords = db.Column(db.String(250), nullable=True)
    slug = db.Column(db.String(500), nullable=True)

    def __repr__(self):
        return '<ContentLanguage %r>' % self.id


class ContentImage(Base):
    __tablename__ = 'content_image'

    content_id = db.Column(db.Integer, ForeignKey('content.id'), nullable=True)
    language_id = db.Column(db.Integer, ForeignKey('language.id'), nullable=False)
    image_type = db.Column(db.Integer, nullable=False, default=ImageType.image)
    order_number = db.Column(db.Integer, nullable=True, default=1)
    title = db.Column(db.String(250), nullable=True)
    image_url = db.Column(db.String(250), nullable=False)
    mobile_image_url = db.Column(db.String(250), nullable=True)
    external_video_type = db.Column(db.Integer, nullable=True, default=ExternalVideoType.youtube)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<ContentImage %r>' % self.id
