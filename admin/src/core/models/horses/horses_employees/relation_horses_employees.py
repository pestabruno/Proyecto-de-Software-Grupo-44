from src.core.database import db

horses_employees = db.Table(
    'horses_employees',
    db.Column(
        'horse_id',
        db.Integer,
        db.ForeignKey('horse.id'),
        primary_key=True),
    db.Column(
        'employee_id',
        db.Integer,
        db.ForeignKey('employee.id'),
        primary_key=True))
