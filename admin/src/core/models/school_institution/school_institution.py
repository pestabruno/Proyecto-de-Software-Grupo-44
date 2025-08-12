from src.core.database import db


class School_institution_Data(db.Model):
    __tablename__ = 'school_ins'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(255), nullable=False)
    year = db.Column(db.String(255), nullable=False)
    remarks = db.Column(db.String(255), nullable=False)

    jya = db.relationship('JyA', back_populates='school_institution')
