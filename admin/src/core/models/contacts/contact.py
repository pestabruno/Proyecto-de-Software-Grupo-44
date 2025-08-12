from src.core.database import db
from datetime import datetime


class Contact(db.Model):
    __tablename__ = 'contact'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    mail = db.Column(db.String(255), nullable=False)
    body = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)

    # Esto es lo del admin
    comment = db.Column(db.String(255), nullable=True)
    status = db.Column(db.Boolean(), default=False, nullable=False)

    def to_dict(self):
        """Convierte el objeto Contact a un diccionario."""
        return {
            'id': self.id,
            'created_at': self.created_at.strftime('%Y-%m-%d'),
            'name': self.name,
            'mail': self.mail,
            'body': self.body,
            'status': self.status,
            'comment': self.comment,
        }
