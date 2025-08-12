from src.core.database import db
from src.core.models.roles import get_permissions_for_role


def user_has_permission(permission, role):
    user_permissions = get_permissions_for_role(role)
    return permission in user_permissions
