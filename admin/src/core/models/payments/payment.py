from src.core.models.payments.payment_type import PaymentType
from src.core.database import db


class Payment(db.Model):
    __tablename__ = 'payment'

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    payment_type_id = db.Column(
        db.Integer,
        db.ForeignKey('payment_type.id'),
        nullable=False)
    beneficiary_id = db.Column(
        db.Integer,
        db.ForeignKey('employee.id'),
        nullable=True)

    payment_type = db.relationship(PaymentType, back_populates='payments')
    employee = db.relationship('Employee', back_populates='payments')
