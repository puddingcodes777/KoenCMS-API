from app import db
from app.db_models.base import Base
from sqlalchemy import ForeignKey
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from config import configuration
from app.helpers.models import RecordStatus, UserPermission
from sqlalchemy.orm import column_property


class UserRole(Base):
    __tablename__ = 'user_role'

    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<UserRole %r>' % self.id


class UserPermissionType(Base):
    __tablename__ = 'user_permission_type'

    permission_type = db.Column(db.Integer, nullable=False, default=UserPermission.none)
    group = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(200), nullable=False)

    def __init__(self, permission_type, group, name):
        self.permission_type = permission_type
        self.group = group
        self.name = name

    def __repr__(self):
        return '<UserPermissionType %r>' % self.id


class UserRolePermission(Base):
    __tablename__ = 'user_role_permission'

    user_role_id = db.Column(db.Integer, ForeignKey('user_role.id'), nullable=False)
    permission_type = db.Column(db.Integer, nullable=False, default=UserPermission.none)
    permission_value = db.Column(db.Boolean, default=False)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self):
        self.status = RecordStatus.active

    def __repr__(self):
        return '<UserRolePermission %r>' % self.id


class User(Base):
    __tablename__ = 'user'

    name = db.Column(db.String(100), nullable=False)
    lastname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(128), nullable=False)
    password_hash = db.Column(db.String(1000), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    title = db.Column(db.String(50), nullable=True)
    image_url = db.Column(db.String(250), nullable=True)
    user_role_id = db.Column(db.Integer, ForeignKey('user_role.id'), nullable=False)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    full_name = column_property(name + " " + lastname)

    def __init__(self):
        self.status = RecordStatus.active

    @property
    def password(self):
        return ''

    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password, 'pbkdf2:sha512')

    def verify_password(self, password):
        return check_password_hash(pwhash=self.password, password=password)

    def __repr__(self):
        return '<User %r>' % self.id


class UserAccessToken(Base):
    __tablename__ = 'user_access_token'

    user_id = db.Column(db.Integer, ForeignKey('user.id'), nullable=False)
    token = db.Column(db.String(250), nullable=False)
    expire_date = db.Column(db.DateTime, nullable=False)
    ip_address = db.Column(db.String(20), nullable=True)
    user_agent = db.Column(db.String(256), nullable=True)
    status = db.Column(db.Integer, nullable=False, default=RecordStatus.active)

    def __init__(self, user_id, token, ip_address, user_agent):
        self.user_id = user_id
        self.token = token
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.status = RecordStatus.active
        self.expire_date = datetime.now() + timedelta(hours=configuration.ACCESS_TOKEN_EXPIRE_TIME)

    def __repr__(self):
        return '<UserAccessToken %r>' % self.id
