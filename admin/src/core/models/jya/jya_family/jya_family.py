from src.core.database import db


jya_family = db.Table(
    'jya_family',
    db.Column(
        'family_id',
        db.Integer,
        db.ForeignKey('family_member.id'),
        primary_key=True),
    db.Column(
        'jya_id',
        db.Integer,
        db.ForeignKey('jya.id'),
        primary_key=True),
)
