from src.core.database import db

employee_institution_job = db.Table(
    'employee_institution_job',
    db.Column(
        'employee_id',
        db.Integer,
        db.ForeignKey('employee.id'),
        primary_key=True),
    db.Column(
        'institution_job_id',
        db.Integer,
        db.ForeignKey('institution_job.id'),
        primary_key=True))
