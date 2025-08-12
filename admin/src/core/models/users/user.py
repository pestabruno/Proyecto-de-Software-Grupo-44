from src.core.models import users
from src.core.database import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    alias = db.Column(db.String(255), nullable=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password = db.Column(db.LargeBinary, nullable=False)
    status = db.Column(db.Boolean, default=True, nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)

    role = db.relationship('Role')
    employee = db.relationship(
        'Employee',
        uselist=False,
        back_populates='user')
    articles = db.relationship(
        'Article',
        back_populates='user',
        cascade="all, delete-orphan")
