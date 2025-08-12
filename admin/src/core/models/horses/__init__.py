from src.core.database import db
from src.core.models.horses.horse import Horse
from sqlalchemy import asc, desc, func
from datetime import datetime
from src.core.models.documents import delete_document, get_file_name, delete_bd_document


def get_employee_obj(id):
    """Obtiene y retorna un empleado a partir de su id"""
    from src.core.models.employees import get_employee
    return get_employee(id)


def create_horse(**kwargs):
    '''Crea un caballo a partir de los argumentos recibidos'''
    horse = Horse(**kwargs)
    db.session.add(horse)
    db.session.commit()


def get_horse(id):
    '''Retorna un diccionario de un caballo a partir del id recibido por parametro'''
    horse = Horse.query.get(id)
    if horse:
        return to_dict(horse)
    else:
        return None


def get_all_horses():
    '''Retorna un arreglo de caballos convertidos a diccionarios'''
    horses = Horse.query.all()
    return [to_dict(horse) for horse in horses]


def search_horses(
        name=None,
        ja=None,
        order_by=None,
        order_direction='asc',
        page_number=1):
    '''Retorna un arreglo de caballos filtrados por x campos'''
    query = Horse.query
    if name:
        query = query.filter(Horse.name.ilike(f'%{name}%'))
    if ja:
        query = query.filter(Horse.ja_types.ilike(f'%{ja}%'))
    if order_by:
        order_field = None
        if order_by == 'name':
            order_field = Horse.name
        elif order_by == 'birth_date':
            order_field = Horse.birth_date
        elif order_by == 'entry_date':
            order_field = Horse.entry_date
        if order_field:
            if order_direction == 'asc':
                query = query.order_by(asc(order_field))
            elif order_direction == 'desc':
                query = query.order_by(desc(order_field))
    if page_number < 1:
        page_number = 1
    pagination = query.paginate(page=page_number, per_page=25, error_out=False)

    horses = pagination.items
    total_pages = pagination.pages

    horses_dict = [to_dict(horse) for horse in horses]

    return horses_dict, total_pages


def update_horse(id, **kwargs):
    '''Obtiene el caballo a partir de la id pasada por parametro y actualiza sus datos a partir de los argumentos'''
    horse = Horse.query.get(id)

    if 'name' in kwargs:
        horse.name = kwargs['name']
    if 'birth_date' in kwargs:
        horse.birth_date = datetime.strptime(kwargs['birth_date'], '%Y-%m-%d')
    if 'sex' in kwargs:
        horse.sex = kwargs['sex']
    if 'breed' in kwargs:
        horse.breed = kwargs['breed']
    if 'coat_color' in kwargs:
        horse.coat_color = kwargs['coat_color']
    if 'acquisition_type' in kwargs:
        horse.acquisition_type = kwargs['acquisition_type']
    if 'entry_date' in kwargs:
        horse.entry_date = datetime.strptime(kwargs['entry_date'], '%Y-%m-%d')
    if 'assigned_location' in kwargs:
        horse.assigned_location = kwargs['assigned_location']
    if 'ja_types' in kwargs:
        horse.ja_types = kwargs['ja_types']

    db.session.commit()


def delete_horse(id):
    '''Obtiene al caballo a partir de su id, si existe entonces lo elimina'''
    horse = Horse.query.get(id)

    if horse:
        for document in horse.documents:
            if not document.external_link:
                bucket_name = "grupo44"
                file_name = get_file_name(document.url)
                delete_document(bucket_name=bucket_name, file_name=file_name)
            delete_bd_document(id=document.id)

        horse.employees.clear()
        db.session.delete(horse)
        db.session.commit()
        return True
    else:
        return False


def assign_employee(horse_id, employee_id):
    '''Asgina al caballo un empleado recibido por parametro '''

    horse = Horse.query.get(horse_id)
    employee = get_employee_obj(employee_id)

    if horse and employee:
        if employee not in horse.employees:
            horse.employees.append(employee)
            db.session.commit()
            return True
        else:
            return False
    return False


def unassign_employee(horse_id, employee_id):
    '''Desasgina un empleado del caballo recibido por parametro'''

    horse = Horse.query.get(horse_id)
    employee = get_employee_obj(employee_id)
    if horse and employee:
        if employee in horse.employees:
            horse.employees.remove(employee)
            db.session.commit()
            return True
        else:
            return False
    return False


def to_dict(horse):
    '''Retorna un diccionario a partir del caballo recibido por parametro'''
    from src.core.models.employees import serialize_employee
    employees = [serialize_employee(employee) for employee in horse.employees]

    return {
        'id': horse.id,
        'name': horse.name,
        'birth_date': horse.birth_date,
        'sex': horse.sex,
        'breed': horse.breed,
        'coat_color': horse.coat_color,
        'acquisition_type': horse.acquisition_type,
        'entry_date': horse.entry_date,
        'assigned_location': horse.assigned_location,
        'ja_types': horse.ja_types,
        'employees': employees,
        'documents': [
            create_document_dict(document) for document in horse.documents]}


def create_document_dict(document):
    '''Retorna un diccionario con la información básica de un documento'''
    return {
        'id': document.id,
        'título': document.title,
        'tipo_id': document.document_type.id,
        'tipo': document.document_type.name,
        'url': document.url,
        'enlace_externo': document.external_link,
        'creado_el': document.created_at,
        'actualizado_el': document.updated_at
    }


def get_horses_by_location():
    """Consulta la cantidad de caballos por sede."""
    result = db.session.query(
        Horse.assigned_location.label('location'),
        func.count(Horse.id).label('horse_count')
    ).group_by(Horse.assigned_location).all()

    return [{"location": row.location, "horse_count": row.horse_count}
            for row in result]
