from src.core.database import db
from src.core.models.professions.profession import Profession


def get_all_professions():
    """devuelve una lista con todas las profesiones, con la clave traducida a español"""
    professions = Profession.query.all()
    return [{'id': profession.id, 'nombre': profession.name}
            for profession in professions]


def delete_profession(id):
    """elimina una profesion a partir de su id, retorna True si se elimino correctamente, False si no se encontro"""
    profession = Profession.query.get(id)
    if profession:
        db.session.delete(profession)
        db.session.commit()
        return True
    else:
        return False


def add_profession(name):
    """agrega una profession a la base de datos, retorna la profession creada"""
    new_profession = Profession(
        name=name
    )
    db.session.add(new_profession)
    db.session.commit()
    return new_profession.id


def update_profession(id, name):
    """actualiza una profesion con los datos proporcionados, retorna True si se actualizo correctamente, False si no se encontro"""
    profession = Profession.query.get(id)
    if profession:
        profession.name = name
        db.session.commit()
        return True
    else:
        return False
