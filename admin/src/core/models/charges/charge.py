from src.core.database import db


class Charge(db.Model):

    __tablename__: 'charge'

    id = db.Column(db.Integer, primary_key=True)
    jya_id = db.Column(db.Integer, db.ForeignKey('jya.id'), nullable=False)
    payment_date = db.Column(db.Date, nullable=False)
    payment_type_id = db.Column(
        db.Integer,
        db.ForeignKey('payment_type.id'),
        nullable=False)
    amount = db.Column(db.Float, nullable=False)
    employee_id = db.Column(
        db.Integer,
        db.ForeignKey('employee.id'),
        nullable=False)
    comments = db.Column(db.String(255), nullable=True)
    in_debt = db.Column(db.Boolean, nullable=False, default=False)

    payment_type = db.relationship('PaymentType', back_populates='charges')
    employee = db.relationship('Employee', back_populates='charges')
    jya = db.relationship('JyA', back_populates='charges')
