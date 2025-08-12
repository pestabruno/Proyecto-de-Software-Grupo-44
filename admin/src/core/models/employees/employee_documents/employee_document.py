from src.core.database import db

employee_document = db.Table(
    'employee_document',
    db.Column(
        'employee_id',
        db.Integer,
        db.ForeignKey('employee.id'),
        primary_key=True),
    db.Column(
        'document_id',
        db.Integer,
        db.ForeignKey('document.id'),
        primary_key=True))
