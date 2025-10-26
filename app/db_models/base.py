from app import db


class Base(db.Model):
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    created_date = db.Column(db.DateTime, default=db.func.now(), index=True, nullable=False)
    created_by_id = db.Column(db.Integer, index=True, nullable=False)
    modified_date = db.Column(db.DateTime, onupdate=db.func.now(), index=True, nullable=True)
    modified_by_id = db.Column(db.Integer, index=True, nullable=True)
    is_delete = db.Column(db.Boolean, default=False, index=True, nullable=False)
    deleted_date = db.Column(db.DateTime, index=True, nullable=True)
    deleted_by_id = db.Column(db.Integer, index=True, nullable=True)
