from src.core.models.employees.professions import employee_profession
from src.core.database import db
from src.core.models.employees.professions.employee_profession import employee_profession
from src.core.models.professions.profession import Profession


def get_employee_professions(employee_id):
    """retorna una lista con las profesiones del empleado"""
    query = db.select(Profession).join(employee_profession).filter(
        employee_profession.c.employee_id == employee_id)
    results = db.session.execute(query).scalars().all()
    return results


def get_professions_names(employee_id):
    """retorna una lista con los nombres de las profesiones del empleado"""
    query = db.select(
        Profession.name).join(employee_profession).filter(
        employee_profession.c.employee_id == employee_id)
    results = db.session.execute(query).fetchall()
    return [name for (name,) in results]
