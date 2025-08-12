from src.core.database import db
from src.core.models.roles_permissions.rolepermission import role_permission


class Permission(db.Model):
    __tablename__ = 'permission'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True, nullable=False)

    roles = db.relationship(
        'Role',
        secondary=role_permission,
        back_populates='permissions')
