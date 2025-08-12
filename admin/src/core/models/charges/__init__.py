from src.core.database import db
from sqlalchemy import extract, func
from src.core.models.charges.charge import Charge
from datetime import datetime


def create_charge(**kwargs):
    '''Crea un cobro a partir de los argumentos y los sube a la base de datos'''
    charge = Charge(**kwargs)
    db.session.add(charge)
    db.session.commit()


def get_charge(id):
    '''Retorna un cobro en forma de diccionario a partir del id, si no se encuentra retorna None'''
    charge = Charge.query.get(id)
    if charge:
        return to_dict(charge)
    else:
        return None


def update_charge(id, **kwargs):
    '''Obtiene al cobro a partir del id pasado por parametro, luego lo modifica segun los argumentos que se reciban'''
    charge = Charge.query.get(id)
    for key, value in kwargs.items():
        setattr(charge, key, value)
    db.session.commit()


def delete_charge(id):
    '''Obtiene el cobro a partir del id proporcionado, si existe lo elimina'''
    charge = Charge.query.get(id)
    if charge:
        db.session.delete(charge)
        db.session.commit()
        return True
    else:
        return False


def search_charges(
        employee_name_lastname=None,
        jya_name_lastname=None,
        payment_method=None,
        start_date=None,
        end_date=datetime.utcnow(),
        order_by='payment_date',
        order_direction='desc',
        page_number=1):
    '''Retorna un arreglo de cobros como diccionarios, los cuales fueron filtrados por x criterios '''
    from src.core.models.employees.employee import Employee
    from src.core.models.payments.payment_type import PaymentType
    from src.core.models.jya.jya import JyA
    from sqlalchemy import asc, desc, or_
    from datetime import datetime

    query = Charge.query.join(
        Employee,
        Charge.employee_id == Employee.id) .join(
        PaymentType,
        Charge.payment_type_id == PaymentType.id) .join(
            JyA,
        Charge.jya_id == JyA.id)

    if employee_name_lastname:
        query = query.filter(or_(
            Employee.name.ilike(f'%{employee_name_lastname}%'),
            Employee.lastname.ilike(f'%{employee_name_lastname}%'),
            (Employee.name + ' ' + Employee.lastname).ilike(f'%{employee_name_lastname}%')
        ))

    if jya_name_lastname:
        query = query.filter(or_(
            JyA.name.ilike(f'%{jya_name_lastname}%'),
            JyA.lastname.ilike(f'%{jya_name_lastname}%'),
            (JyA.name + ' ' + JyA.lastname).ilike(f'%{jya_name_lastname}%')
        ))

    if payment_method:
        query = query.filter(Charge.payment_type_id == payment_method)

    if start_date and end_date:
        query = query.filter(Charge.payment_date.between(start_date, end_date))
    elif start_date:
        query = query.filter(
            Charge.payment_date.between(
                start_date,
                datetime.now().strftime('%Y-%m-%d')))

    if order_by:
        order_field = None
        if order_by == 'payment_date':
            order_field = Charge.payment_date
        elif order_by == 'amount':
            order_field = Charge.amount
        elif order_by == 'employee_name':
            order_field = Employee.name
        elif order_by == 'jya_name':
            order_field = JyA.name

        if order_field:
            if order_direction == 'asc':
                query = query.order_by(asc(order_field))
            elif order_direction == 'desc':
                query = query.order_by(desc(order_field))

    if page_number < 1:
        page_number = 1

    pagination = query.paginate(page=page_number, per_page=25, error_out=False)

    charges = pagination.items
    total_pages = pagination.pages

    charges_dict = [to_dict(charge) for charge in charges]

    return charges_dict, total_pages


def get_charges_debt():
    from src.core.models.jya import JyA
    charges_in_debt = Charge.query.join(JyA).filter(Charge.in_debt).all()

    result = []
    for charge in charges_in_debt:
        result.append({
            "jya_name": f"{charge.jya.name} {charge.jya.lastname}",  # Correcto
            "payment_date": charge.payment_date,
            "amount": charge.amount,
        })

    return result


def get_charges_per_month():
    ''' Agrupamos los datos de ingresos x anio y mes, sumando los montos y lo retornamos'''

    result = (
        db.session.query(
            extract('year', Charge.payment_date).label('year'),
            extract('month', Charge.payment_date).label('month'),
            func.sum(Charge.amount).label('total_income')
        )
        .filter(Charge.in_debt == False)  # Agregar el filtro a la consulta
        .group_by('year', 'month')  # Agrupar por año y mes
        .order_by('year', 'month')  # Ordenar cronológicamente
        .all()
    )
    return result


def to_dict(charge):
    '''Convierte el cobro recibido por parametro en un diccionario'''
    return {
        'id': charge.id,
        'jya_id': charge.jya_id,
        'jya_name': charge.jya.name,
        'jya_lastname': charge.jya.lastname,
        'payment_date': charge.payment_date.strftime('%Y-%m-%d'),
        'payment_type_id': charge.payment_type.id,
        'payment_name': charge.payment_type.name,
        'amount': charge.amount,
        'employee_id': charge.employee_id,
        'employee_name': charge.employee.name,
        'employee_lastname': charge.employee.lastname,
        'comments': charge.comments,
        'in_debt': charge.in_debt
    }
