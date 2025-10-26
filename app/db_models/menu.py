from app import db
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from app.helpers.models import RecordStatus, LinkTarget, LinkType, MenuGroup
from sqlalchemy.orm import relationship


class Menu(Base):
    __tablename__ = 'menu'

    menu_group = db.Column(db.Integer, nullable=False, default=MenuGroup.main_left)
    main_menu_id = db.Column(db.Integer, ForeignKey('menu.id'), nullable=True)
    order_number = db.Column(db.Integer, nullable=False, default=1)
    link_target = db.Column(db.String(50), nullable=False, default=LinkTarget.parent)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    language_list = relationship("MenuLanguage", backref="menu")

    def __init__(self):
        self.link_target = LinkTarget.parent
        self.status = RecordStatus.active

    def __repr__(self):
        return '<Menu %r>' % self.id


class MenuLanguage(Base):
    __tablename__ = 'menu_language'

    menu_id = db.Column(db.Integer, ForeignKey('menu.id'), nullable=False)
    language_id = db.Column(db.Integer, ForeignKey('language.id'), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    link_type = db.Column(db.Integer, nullable=False, default=LinkType.content_category)
    link = db.Column(db.String(250), nullable=False)
    image_url = db.Column(db.String(250), nullable=True)
    mobile_image_url = db.Column(db.String(250), nullable=True)

    def __init__(self):
        self.link_type = LinkType.content_category

    def __repr__(self):
        return '<MenuLanguage %r>' % self.id
