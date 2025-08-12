from src.core.database import db
from src.core.models.family_member.family_member import FamilyMember


def get_jya(id):
    from src.core.models.jya import get_jya_obj
    return get_jya_obj(id)


def create_fmember(jya_id, **kwargs):
    """crea un miembro de familia para un jya"""
    existing_member = FamilyMember.query.filter_by(dni=kwargs['dni']).first()

    if existing_member:
        existing_jya = get_jya(jya_id)
        existing_jya.family_members.append(existing_member)
        db.session.commit()
        return f"Miembro con DNI {
            kwargs['dni']} ya existe. y se lo agrego a la lista de familiares"

    fm = FamilyMember(**kwargs)
    db.session.add(fm)
    jya = get_jya(jya_id)
    if jya:
        jya.family_members.append(fm)

    db.session.commit()
    return f"Miembro con DNI {kwargs['dni']} creado exitosamente."


def get_fmember(id):
    """obtiene y retorna un miembro de familia de un jya por su id, retorna None si no existe"""
    fm = FamilyMember.query.get(id)
    if fm:
        return to_dict(fm)
    else:
        return None


def get_all_members(jya_id):
    """"Obtiene y retorna todos los miembros de familia de un jya"""
    jya = get_jya(jya_id)
    if jya.family_members:
        return [to_dict(member) for member in jya.family_members]


def delete_fm(family_member_id, jya_id):
    """elimina un miembro de familia de un jya por su id, retorna True si se eliminó correctamente, False si no se encontró el miembro"""
    fm = FamilyMember.query.get(family_member_id)
    jya = get_jya(jya_id)

    if fm and jya:
        if jya in fm.jya:
            fm.jya.remove(jya)
            db.session.commit()

        remaining_relations = len(fm.jya)
        if remaining_relations == 0:
            db.session.delete(fm)
            db.session.commit()


def to_dict(fm):
    """Crea un to_dict para un miembro de familia de un jya"""
    return {
        'id': fm.id,
        'familiarity': fm.familiarity,
        'name': fm.name,
        'lastname': fm.lastname,
        'dni': fm.dni,
        'phone': fm.phone,
        'address': fm.address,
        'email': fm.email,
        'scholarship_level': fm.scholarship_level,
        'job_or_occupation': fm.job_or_ocupation,
    }
