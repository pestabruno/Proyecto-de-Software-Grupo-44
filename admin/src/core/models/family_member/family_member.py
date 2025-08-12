from src.core.database import db
from src.core.models.jya.jya_family.jya_family import jya_family


class FamilyMember(db.Model):
    __tablename__ = 'family_member'

    id = db.Column(db.Integer, primary_key=True)
    familiarity = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    lastname = db.Column(db.String(255), nullable=False)
    dni = db.Column(db.String(255), nullable=False, unique=True)
    phone = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    scholarship_level = db.Column(db.String(255), nullable=True)
    job_or_ocupation = db.Column(db.String(255), nullable=False)

    jya = db.relationship(
        'JyA',
        secondary=jya_family,
        back_populates='family_members')
