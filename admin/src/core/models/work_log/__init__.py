from src.core.database import db
from src.core.models.work_log.work_log import WorkLog
from sqlalchemy import func, desc


def create_worklog_data(**kwargs):
    '''Crea un worklog a partir de los argumentos recibidos'''
    work = WorkLog(**kwargs)
    db.session.add(work)
    db.session.commit()


def get_worklog(jya_id):
    '''Retorna un diccionario de un worklog a partir del id recibido por parametro'''
    work = WorkLog.query.filter(WorkLog.jya_id == jya_id).first()
    if work:
        return worklog_to_dict(work)
    else:
        return None


def delete_worklog_data(id):
    '''Obtiene un worklog a partir de su id, si existe entonces lo elimina'''
    work = WorkLog.query.get(id)

    if work:
        db.session.delete(work)
        db.session.commit()
        return True
    else:
        return False


def get_propuestas_ranking():
    ranking = (
        db.session.query(
            WorkLog.proposal,
            func.count(WorkLog.proposal).label('count')
        )
        .group_by(WorkLog.proposal)
        .order_by(desc('count'))
        .all()
    )
    # Crear un diccionario con la estructura adecuada
    ranking_data = [
        {'proposal': proposal, 'count': count} for proposal, count in ranking
    ]
    return ranking_data


def worklog_to_dict(worklog):
    '''Retorna un diccionario a partir del worklog recibido por parametro'''

    dias = [
        'Lunes',
        'Martes',
        'Miércoles',
        'Jueves',
        'Viernes',
        'Sábado',
        'Domingo']
    return {
        'id': worklog.id,
        'jya_id': worklog.jya_id,
        'proposal': worklog.proposal,
        'condition': worklog.condition,
        'site': worklog.site,
        'day': {dias[i]: 'Sí' if worklog.day[i] else 'No' for i in range(len(dias))},
        'professor': {
            'name': worklog.professor.name if worklog.professor else None,
            'lastname': worklog.professor.lastname if worklog.professor else None
        },
        'conductor': {
            'name': worklog.conductor.name if worklog.conductor else None,
            'lastname': worklog.conductor.lastname if worklog.conductor else None
        },
        'assistant': {
            'name': worklog.assistant.name if worklog.assistant else None,
            'lastname': worklog.assistant.lastname if worklog.assistant else None
        },
        'horse': {
            'name': worklog.horse.name if worklog.horse else None
        }
    }
