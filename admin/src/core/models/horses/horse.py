from src.core.database import db
from datetime import datetime
from src.core.models.horses.horses_employees.relation_horses_employees import horses_employees
from src.core.models.horses.horses_documents.horse_document import horse_document


class Horse(db.Model):
    __tablename__ = 'horse'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    sex = db.Column(db.String(10), nullable=False)
    breed = db.Column(db.String(100), nullable=False)
    coat_color = db.Column(db.String(50))
    acquisition_type = db.Column(db.String(50))
    entry_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    assigned_location = db.Column(db.String(100), nullable=False)
    ja_types = db.Column(db.String(255))

    work_log = db.relationship('WorkLog', back_populates='horse')

    employees = db.relationship(
        "Employee",
        secondary=horses_employees,
        back_populates='horses')
    documents = db.relationship(
        "Document",
        secondary=horse_document,
        back_populates='horse')
