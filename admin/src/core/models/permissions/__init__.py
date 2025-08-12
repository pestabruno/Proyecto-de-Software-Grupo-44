from src.core.database import db
from src.core.models.permissions.permission import Permission


def create_permission(name):
    """crea un permiso con el nombre proporcionado, retorna un error o None si se creo correctamente"""
    permission = Permission.query.filter(Permission.name == name).first()
    if (permission):
        return 'La permiso ya está registrado.'
    if (not is_valid_format(name)):
        return 'El formato del permiso no es válido'
    permission = Permission(name=name)
    db.session.add(permission)
    db.session.commit()
    return None


def is_valid_format(s):
    """verifica que el nombre del permiso cumpla con el patron 'modulo_accion'"""
    if '_' not in s:
        return False

    parts = s.split('_')

    return len(parts) == 2 and all(part.strip() for part in parts)
