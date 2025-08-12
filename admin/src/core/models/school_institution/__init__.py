from src.core.database import db
from src.core.models.school_institution.school_institution import School_institution_Data


def create_school(**kwargs):
    ''' Crea una escuela a partir de los parametros recibidos '''
    school = School_institution_Data(**kwargs)
    db.session.add(school)
    db.session.commit()

    return school


def get_school(id):
    ''' Recibe el id de una escuela por parametro, consulta si existe y la retorna en un diccionario'''
    school = School_institution_Data.query.get(id)
    if school:
        return to_dict(school)
    else:
        return None


def delete_school(id):
    ''' Recibe el id de la escuela por parametro, consulta si existe y lo elimina'''
    school = School_institution_Data.query.get(id)
    if school:
        db.session.delete(school)
        db.session.commit()
        return True
    else:
        return False


def to_dict(school):
    '''Retorna un diccionario a partir de un Escuela recibida por parametro'''
    return {
        'id': school.id,
        'name': school.name,
        'address': school.address,
        'phone': school.phone,
        'year': school.year,
        'remarks': school.remarks
    }
