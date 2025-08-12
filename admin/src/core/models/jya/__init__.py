from src.core.database import db
from src.core.models.jya.jya import JyA
from sqlalchemy import asc, desc, func
from datetime import datetime
from src.core.models.family_member import get_all_members
from src.core import validations


def create_jya(**kwargs):
    '''Creo un jya a partir de los parametros recibidos'''
    jya = JyA(**kwargs)
    db.session.add(jya)
    db.session.commit()
    return to_dict(jya)


def get_jya(id):
    '''Retorno un jya a partir de un id que me llega por parametro, consulto si existe y si es verdadero lo retorno'''
    jya = JyA.query.get(id)
    if jya:
        return to_dict(jya)
    else:
        return None


def get_jya_obj(id):
    '''Retorno el objeto del jya a partir de una ID'''
    jya = JyA.query.get(id)
    if jya:
        return jya
    else:
        return None


def get_all_jya():
    '''Retorno un arreglo de jyas convertidos a diccionarios'''
    jyas = JyA.query.all()
    return [to_dict(jya) for jya in jyas]


def search_jya(
        name=None,
        lastname=None,
        dni=None,
        order_by=None,
        order_direction='asc',
        page_number=1):
    '''Retorno un arrreglo de jyas filtrados por x campos'''
    query = JyA.query

    if name:
        query = query.filter(JyA.name.ilike(f'%{name}%'))
    if lastname:
        query = query.filter(JyA.lastname.ilike(f'%{lastname}%'))
    if dni:
        query = query.filter(JyA.dni.ilike(f'%{dni}%'))
    if order_by:
        order_field = None
        if order_by == 'name':
            order_field = JyA.name
        elif order_by == 'lastname':
            order_field = JyA.lastname
        elif order_by == 'dni':
            order_field = JyA.dni
        if order_field:
            if order_direction == 'asc':
                query = query.order_by(asc(order_field))
            elif order_direction == 'desc':
                query = query.order_by(desc(order_field))
    if page_number < 1:
        page_number = 1
    pagination = query.paginate(page=page_number, per_page=25, error_out=False)

    jyas = pagination.items
    total_pages = pagination.pages

    jyas_dict = [to_dict(jya) for jya in jyas]

    for jya in jyas_dict:
        family_members = get_all_members(jya['id'])
        jya['family_members'] = family_members

    return jyas_dict, total_pages


def update_jya(id, **kwargs):
    '''me llega los datos a actualizar del jya, hago una query para encontrarlo y actualizo su informacion'''
    jya = JyA.query.get(id)

    for key, value in kwargs.items():
        setattr(jya, key, value)

    db.session.commit()


def delete_jya(id):  # Busco por id al employee, si lo encuentro lo elimino de la db y retorno true
    '''Me llega un id de jya, verifico que exista y lo elimino'''
    jya = JyA.query.get(id)
    if jya:
        db.session.delete(jya)
        db.session.commit()
        return True
    else:
        return False


def assign_school(id, school):
    '''Me llega un id y un shcool por parametro, y los conecto'''
    jya = JyA.query.get(id)
    if jya is None:
        return "JyA no encontrado"

    jya.id_school = school.id
    db.session.commit()


def has_school(id):
    """ Retorna True si el JyA tiene una escuela asignada, False si no tiene """
    jya = JyA.query.get(id)
    if jya:
        return jya.id_school
    return False


def get_amount_scholarship():
    amount = JyA.query.filter_by(scholarship=True).all()

    result = (
        db.session.query(
            JyA.scholarship,
            func.count(JyA.id).label('count')
        )
        .group_by(JyA.scholarship)
        .all()
    )
    return result


def count_people_with_cud():

    with_cud = db.session.query(
        func.count(
            JyA.id)).filter(
        JyA.handicapped_certificate).scalar()

    without_cud = db.session.query(func.count(JyA.id)).filter(
        JyA.handicapped_certificate == False).scalar()

    return with_cud, without_cud


def to_dict(jya):
    """ Convierte un objeto JyA en un diccionario """
    return {
        'id': jya.id,
        'name': jya.name,
        'lastname': jya.lastname,
        'dni': jya.dni,
        'birthday': jya.birthday,
        'place_of_birth': jya.place_of_birth,
        'address': jya.address,
        'phone': jya.phone,
        'scholarship': jya.scholarship,
        'scholarship_rate': jya.scholarship_rate,
        'handicapped_certificate': jya.handicapped_certificate,
        'handicapped_reason': jya.handicapped_reason,
        'CUA_apply': jya.CUA_apply,
        'CUA_desc': jya.CUA_desc,
        'pension_benefit': jya.pension_benefit,
        'pension_desc': jya.pension_desc,
        'insurance': jya.insurance,
        'afilliate_number': jya.afilliate_number,
        'curatela': jya.curatela,
        'insurance_desc': jya.insurance_desc,
        'professional_incharge': jya.professional_incharge,
        'id_school': jya.id_school,
        'emergency_name': jya.emergency_name,
        'emergency_phone': jya.emergency_phone,
        'emergency_relation': jya.emergency_relation
    }
