from src.core.models.employees.institution_jobs.institution_job import employee_institution_job
from src.core.database import db


def get_employee_institution_job(employee_id):
    from src.core.models.institution_jobs.institution_job import InstitutionJob
    """retorna una lista con los trabajos en instituciones del empleado"""
    query = db.select(InstitutionJob).join(employee_institution_job).filter(
        employee_institution_job.c.employee_id == employee_id)
    results = db.session.execute(query).scalars().all()
    return results


def get_institution_job_names(employee_id):
    from src.core.models.institution_jobs.institution_job import InstitutionJob
    """retorna una lista con los nombres de los trabajos en instituciones del empleado"""
    query = db.select(
        InstitutionJob.position).join(employee_institution_job).filter(
        employee_institution_job.c.employee_id == employee_id)
    results = db.session.execute(query).fetchall()
    return [name for (name,) in results]
