from src.core.database import db

employee_profession = db.Table(
    'employee_profession',
    db.Column(
        'employee_id',
        db.Integer,
        db.ForeignKey('employee.id'),
        primary_key=True),
    db.Column(
        'profession_id',
        db.Integer,
        db.ForeignKey('profession.id'),
        primary_key=True))
