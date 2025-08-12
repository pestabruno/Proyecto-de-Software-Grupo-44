from src.core.database import db


class EmergencyContact(db.Model):
    __tablename__ = 'emergency_contact'

    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(
        db.Integer,
        db.ForeignKey('employee.id'),
        nullable=True)

    name = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(255), nullable=False)
    relationship = db.Column(db.String(255), nullable=True)

    employee = db.relationship('Employee', back_populates='emergency_contact')

    def as_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
