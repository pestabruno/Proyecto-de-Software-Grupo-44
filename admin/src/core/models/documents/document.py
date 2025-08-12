from src.core.models.documents.document_type.document_type import DocumentType
from src.core.database import db
from src.core.models.employees.employee_documents.employee_document import employee_document
from src.core.models.horses.horses_documents.horse_document import horse_document
from datetime import datetime
from src.core.models.jya.jya_documents.jya_document import jya_document


class Document(db.Model):
    __tablename__ = 'document'

    id = db.Column(db.Integer, primary_key=True, )
    title = db.Column(db.String(255), nullable=False)
    type = db.Column(
        db.Integer,
        db.ForeignKey(
            'document_type.id',
            ondelete='CASCADE'),
        nullable=False)
    url = db.Column(db.String(255), nullable=False)
    external_link = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)

    document_type = db.relationship(DocumentType, back_populates='document')
    employee = db.relationship(
        'Employee',
        secondary=employee_document,
        back_populates='documents')
    horse = db.relationship(
        'Horse',
        secondary=horse_document,
        back_populates='documents')
    jya = db.relationship(
        'JyA',
        secondary=jya_document,
        back_populates='documents')
