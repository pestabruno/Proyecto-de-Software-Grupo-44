from src.core.models.roles.role import Role
from src.core.database import db
from src.core.models.roles_permissions.rolepermission import role_permission


def get_role_id(role):
    """devuelve el id del primer rol con el nombre proporcionado o None si no existe"""
    role = Role.query.filter(Role.name == role).first()
    if role:
        return role.id
    else:
        return None


def get_role_name(role_id):
    """devuelve el nombre del rol con el id proporcionado o None si no existe"""
    role = Role.query.get(role_id)
    if role:
        return role.name
    else:
        return None


def create_role(name):
    """crea un rol con el nombre proporcionado, retorna un error o None si se creo correctamente"""
    role = Role.query.filter(Role.name == name).first()
    if (role):
        return 'El rol ya está registrado.'
    role = Role(name=name)
    db.session.add(role)
    db.session.commit()
    return None


def get_roles():
    """retorna una lista con todos los roles exceptuando el rol 'System Admin'"""
    roles = Role.query.filter(Role.name != 'System Admin').all()
    return roles


def get_permissions_for_role(role_name):
    """retorna una lista con los permisos del rol proporcionado"""
    role = Role.query.filter_by(name=role_name).first()
    if role:
        return [permission.name for permission in role.permissions]
    return []
