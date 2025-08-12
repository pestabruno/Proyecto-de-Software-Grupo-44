from src.core.database import db
from src.core.models.institution_jobs.institution_job import InstitutionJob


def get_all_institutional_jobs():
    """devuelve una lista de diccionarios con todos los puestos de trabajo"""
    institution_jobs = InstitutionJob.query.all()
    return [{'id': job.id, 'position': job.position}
            for job in institution_jobs]


def delete_job(id):
    """elimina un puesto a partir de su id, retorna True si se elimino correctamente, False si no se encontro"""
    job = InstitutionJob.query.get(id)
    if job:
        db.session.delete(job)
        db.session.commit()
        return True
    else:
        return False


def add_job(name):
    """agrega un puesto a la base de datos, retorna el puesto creado"""
    new_job = InstitutionJob(
        position=name
    )
    db.session.add(new_job)
    db.session.commit()
    return new_job.id


def update_job(id, name):
    """actualiza un puesto con los datos proporcionados, retorna True si se actualizo correctamente, False si no se encontro"""
    job = InstitutionJob.query.get(id)
    if job:
        job.position = name
        db.session.commit()
        return True
    else:
        return False
