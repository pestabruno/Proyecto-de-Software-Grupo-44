from src.core.database import db
from src.core.models.employees.professions.employee_profession import employee_profession


class Profession(db.Model):
    __tablename__ = 'profession'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    employees = db.relationship(
        'Employee',
        secondary=employee_profession,
        back_populates='professions')
