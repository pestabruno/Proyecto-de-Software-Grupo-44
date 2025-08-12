from src.core.database import db


class DocumentType(db.Model):
    __tablename__ = 'document_type'

    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)

    document = db.relationship('Document', back_populates='document_type')
