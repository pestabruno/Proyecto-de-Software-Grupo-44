from datetime import datetime
from sqlalchemy import and_, desc, or_

from src.core.models.payments.payment import Payment
from src.core.models.payments.payment_type import PaymentType
from src.core.database import db


def register_payment(
        description,
        date,
        amount,
        payment_type_id,
        beneficiary_id=None):
    """registra un pago en la base de datos a partir de los parametros provistos."""
    payment = Payment(
        description=description,
        date=date,
        amount=amount,
        payment_type_id=payment_type_id,
        beneficiary_id=beneficiary_id
    )
    db.session.add(payment)
    db.session.commit()
    return payment


def get_payment_by_id(payment_id):
    """retorna un pago a partir de su id."""
    return Payment.query.filter_by(id=payment_id).first()


def get_payments():
    """retorna una lista con todos los pagos en la base de datos."""
    return Payment.query.all()


def get_payments_by_type(payment_type_id):
    """retorna una lista de pagos que tengan el tipo de pago con el id provisto."""
    return Payment.query.filter_by(payment_type_id=payment_type_id).all()


def get_payments_by_beneficiary(beneficiary_id):
    """retorna una lista de pagos que tengan como beneficiario al empleado con el id provisto."""
    return Payment.query.filter_by(beneficiary_id=beneficiary_id).all()


def get_payments_by_date_range(start_date, end_date):
    """retorna una lista de pagos que se encuentren en el rango de fechas provisto."""
    return Payment.query.filter(
        Payment.date.between(
            start_date, end_date)).all()


def get_filtered_and_sorted_payments(
        page=1,
        query=None,
        per_page=25,
        sort=None,
        order='asc',
        start_date=None,
        end_date=None,
        payment_type_id=None,
        beneficiary_id=None):
    """Retorna una lista de pagos filtrados y ordenados según los parámetros provistos."""
    from src.core.models.employees.employee import Employee
    base_query = Payment.query

    if sort == 'beneficiario':
        base_query = base_query.join(
            Employee,
            Employee.id == Payment.beneficiary_id,
            isouter=True)

    filters = []

    if query:
        filters.append(Payment.description.ilike(f'%{query}%'))

    if start_date:
        filters.append(
            Payment.date >= datetime.strptime(
                start_date, '%Y-%m-%d').date())

    if end_date:
        filters.append(
            Payment.date <= datetime.strptime(
                end_date, '%Y-%m-%d').date())

    if payment_type_id:
        filters.append(Payment.payment_type_id == payment_type_id)

    if beneficiary_id:
        filters.append(Payment.beneficiary_id == beneficiary_id)

    if filters:
        base_query = base_query.filter(and_(*filters))

    if sort:
        if sort == 'beneficiario':
            sort_column = Employee.name
        elif sort == 'tipo de pago':
            sort_column = Payment.payment_type_id
        elif sort == 'total':
            sort_column = Payment.amount
        elif sort == 'fecha':
            sort_column = Payment.date
        else:
            sort_column = getattr(Payment, sort, None)

        if sort_column is not None:
            if order.lower() == 'desc':
                base_query = base_query.order_by(desc(sort_column))
            else:
                base_query = base_query.order_by(sort_column)
    else:
        base_query = base_query.order_by(Payment.id)

    pagination = base_query.paginate(
        page=page, per_page=per_page, error_out=False)
    payments = pagination.items
    total_pages = pagination.pages

    return payments, total_pages


def delete_payment(payment_id):
    """elimina un pago de la base de datos a partir de su id."""
    payment = get_payment_by_id(payment_id)
    if payment:
        db.session.delete(payment)
        db.session.commit()
        return True
    return False


def get_payment_type_name_by_id(payment_type_id):
    """retorna el nombre de un tipo de pago a partir de su id."""
    payment_type = PaymentType.query.filter_by(id=payment_type_id).first()
    return payment_type.name if payment_type else None


def get_payment_type_by_name(name):
    """retorna un tipo de pago a partir de su nombre."""
    return PaymentType.query.filter_by(name=name).first()


def update_payment(
        payment_id,
        description=None,
        date=None,
        amount=None,
        payment_type_id=None,
        beneficiary_id=None):
    """actualiza un pago en la base de datos a partir de los parametros provistos."""
    payment = get_payment_by_id(payment_id)
    if payment:
        if description:
            payment.description = description
        if date:
            payment.date = date
        if amount:
            payment.amount = amount
        if payment_type_id:
            payment.payment_type_id = payment_type_id
        payment.beneficiary_id = beneficiary_id
        db.session.commit()
        return None
    return 'Error al actualizar el pago'


def get_fullinfo_payment(payment):
    """retorna un diccionario con la información completa de un pago."""
    return {
        'id': payment.id,
        'descripción': payment.description,
        'fecha': payment.date,
        'total': payment.amount,
        'tipo de pago': payment.payment_type.name,
        'payment_type_id': payment.payment_type_id,
        'beneficiary_id': payment.beneficiary_id,
        'beneficiario': f"{
            payment.employee.name} {
            payment.employee.lastname}" if payment.employee else None}


def get_payment_types():
    """retorna los tipos de pagos, id y nombre"""
    return PaymentType.query.all()


def get_payment_types_filtered_by_names(payment_types_names):
    """retorna los tipos de pagos que tengan los nombres provistos"""
    return PaymentType.query.filter(
        PaymentType.name.in_(payment_types_names)).all()
