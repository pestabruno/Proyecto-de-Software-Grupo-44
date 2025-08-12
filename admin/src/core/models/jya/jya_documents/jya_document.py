from src.core.database import db

jya_document = db.Table(
    'jya_document',
    db.Column(
        'jya_id',
        db.Integer,
        db.ForeignKey('jya.id'),
        primary_key=True),
    db.Column(
        'document_id',
        db.Integer,
        db.ForeignKey('document.id'),
        primary_key=True))
