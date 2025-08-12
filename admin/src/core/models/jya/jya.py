from src.core.database import db
from src.core.models.family_member.family_member import FamilyMember
from src.core.models.jya.jya_family.jya_family import jya_family
from src.core.models.school_institution.school_institution import School_institution_Data
from src.core.models.charges.charge import Charge


class JyA(db.Model):
    __tablename__ = 'jya'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    lastname = db.Column(db.String(255), nullable=False)
    dni = db.Column(db.String(255), nullable=False, unique=True)
    birthday = db.Column(db.Date, nullable=False)
    place_of_birth = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(255), nullable=False)
    scholarship = db.Column(db.Boolean, nullable=False)
    scholarship_rate = db.Column(db.Integer, nullable=False)
    handicapped_certificate = db.Column(db.Boolean, nullable=False)
    handicapped_reason = db.Column(db.String(255), default='', nullable=True)
    CUA_apply = db.Column(db.Boolean, nullable=False)
    CUA_desc = db.Column(db.String(255), default='', nullable=True)
    pension_benefit = db.Column(db.Boolean, nullable=False)
    pension_desc = db.Column(db.String(255), default='', nullable=True)
    insurance = db.Column(db.String(255), nullable=False)
    afilliate_number = db.Column(db.Integer, nullable=False)
    curatela = db.Column(db.Boolean, nullable=False)
    insurance_desc = db.Column(db.String(255), nullable=True)
    professional_incharge = db.Column(db.String(255), nullable=False)
    id_school = db.Column(
        db.Integer,
        db.ForeignKey('school_ins.id'),
        unique=True,
        nullable=True)
    emergency_name = db.Column(db.String(255), nullable=False)
    emergency_phone = db.Column(db.String(255), nullable=False)
    emergency_relation = db.Column(db.String(255), nullable=False)

    family_members = db.relationship(
        FamilyMember,
        secondary=jya_family,
        cascade="all,delete",
        back_populates='jya')
    work_log = db.relationship('WorkLog', uselist=False, back_populates='jya')
    school_institution = db.relationship(
        School_institution_Data,
        back_populates='jya',
        cascade='all')
    charges = db.relationship(Charge, back_populates='jya')
    documents = db.relationship(
        "Document",
        secondary='jya_document',
        back_populates='jya')
