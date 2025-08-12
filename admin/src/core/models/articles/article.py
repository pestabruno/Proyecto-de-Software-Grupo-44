from src.core.database import db
from datetime import datetime


class Article(db.Model):
    __tablename__ = 'article'

    id = db.Column(db.Integer, primary_key=True)
    published_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)
    title = db.Column(db.String(50), nullable=False)
    summary = db.Column(db.String(255), nullable=False)
    content = db.Column(db.String(255), nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    user = db.relationship('User', back_populates='articles')

    status = db.Column(db.String(255), nullable=False)
