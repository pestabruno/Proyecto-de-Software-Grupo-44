from src.core.database import db
from src.core.models.employees.institution_jobs.institution_job import employee_institution_job


class InstitutionJob(db.Model):
    __tablename__ = 'institution_job'

    id = db.Column(db.Integer, primary_key=True)
    position = db.Column(db.String(255), nullable=False)

    employee = db.relationship(
        'Employee',
        secondary=employee_institution_job,
        back_populates='institution_jobs')
