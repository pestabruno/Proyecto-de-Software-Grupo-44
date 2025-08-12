from src.core.database import db
from src.core.models.charges.charge import Charge


class PaymentType(db.Model):
    __tablename__ = 'payment_type'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    payments = db.relationship('Payment', back_populates='payment_type')
    charges = db.relationship(Charge, back_populates='payment_type')
