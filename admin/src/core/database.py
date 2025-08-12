from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


def init_db(app):
    db.init_app(app)
    config_db(app)


def config_db(app):
    @app.teardown_request
    def close_db_session(exception=None):
        db.session.remove()


def reset_db():
    """Reinicia la base de datos borrando todo."""
    from src.core.models.employees.employee import Employee
    from src.core.models.employees.emergency_contact import EmergencyContact
    from src.core.models.employees.professions.employee_profession import employee_profession
    from src.core.models.employees.institution_jobs.institution_job import employee_institution_job
    from src.core.models.institution_jobs.institution_job import InstitutionJob
    from src.core.models.professions.profession import Profession
    from src.core.models.users.user import User
    from src.core.models.permissions.permission import Permission
    from src.core.models.roles.role import Role
    from src.core.models.roles_permissions.rolepermission import role_permission
    from src.core.models.horses.horse import Horse
    from src.core.models.horses.horses_employees.relation_horses_employees import horses_employees
    from src.core.models.jya.jya import JyA
    from src.core.models.school_institution.school_institution import School_institution_Data
    from src.core.models.work_log.work_log import WorkLog

    from src.core.models.charges.charge import Charge

    db.drop_all()
    db.create_all()
    print("se reseteo")
