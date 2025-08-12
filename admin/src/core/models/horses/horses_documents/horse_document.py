from src.core.database import db

horse_document = db.Table(
    'horse_document',
    db.Column(
        'horse_id',
        db.Integer,
        db.ForeignKey('horse.id'),
        primary_key=True),
    db.Column(
        'document_id',
        db.Integer,
        db.ForeignKey('document.id'),
        primary_key=True))
