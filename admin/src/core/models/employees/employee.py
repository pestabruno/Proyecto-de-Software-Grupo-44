from src.core.database import db
from src.core.models.employees.professions.employee_profession import employee_profession
from src.core.models.professions.profession import Profession
from src.core.models.employees.emergency_contact import EmergencyContact
from src.core.models.institution_jobs.institution_job import InstitutionJob
from src.core.models.horses.horse import Horse
from src.core.models.horses.horses_employees.relation_horses_employees import horses_employees
from src.core.models.documents.document import Document
from src.core.models.employees.employee_documents import employee_document
from datetime import datetime
from src.core.models.payments import Payment
from src.core.models.employees.institution_jobs.institution_job import employee_institution_job
from src.core.models.jya.jya import JyA
from src.core.models.charges.charge import Charge


class Employee(db.Model):
    __tablename__ = 'employee'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    lastname = db.Column(db.String(255), nullable=False)
    dni = db.Column(db.String(255), nullable=False, unique=True)
    address = db.Column(db.String(255), nullable=False)
    locality = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    insurance = db.Column(db.String(255), nullable=False)
    affiliate_number = db.Column(db.String(255))
    condition = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean(255), nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    user = db.relationship('User', back_populates='employee')
    professions = db.relationship(
        Profession,
        secondary=employee_profession,
        back_populates='employees')
    institution_jobs = db.relationship(
        InstitutionJob,
        secondary=employee_institution_job,
        back_populates='employee')
    emergency_contact = db.relationship(
        EmergencyContact,
        cascade="all, delete",
        back_populates='employee')
    horses = db.relationship(
        Horse,
        secondary=horses_employees,
        back_populates='employees')
    payments = db.relationship(Payment, back_populates='employee')
    documents = db.relationship(
        Document,
        secondary='employee_document',
        back_populates='employee')
    charges = db.relationship(Charge, back_populates='employee')
    professor_work_logs = db.relationship(
        'WorkLog',
        foreign_keys='WorkLog.professor_id',
        back_populates='professor')
    conductor_work_logs = db.relationship(
        'WorkLog',
        foreign_keys='WorkLog.conductor_id',
        back_populates='conductor')
    assistant_work_logs = db.relationship(
        'WorkLog',
        foreign_keys='WorkLog.assistant_id',
        back_populates='assistant')
