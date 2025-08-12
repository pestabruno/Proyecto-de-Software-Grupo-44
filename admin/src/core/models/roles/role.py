from src.core.database import db
from src.core.models.roles_permissions.rolepermission import role_permission


class Role(db.Model):
    __tablename__ = 'role'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True, nullable=False)
    permissions = db.relationship(
        'Permission',
        secondary=role_permission,
        back_populates='roles')
