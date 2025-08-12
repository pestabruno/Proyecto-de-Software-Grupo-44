from src.core.database import db
from sqlalchemy import asc, desc
from datetime import datetime
from src.core.models.contacts.contact import Contact


def create_contact(**kwargs):
    ''' Crea un contacto a partir de los argumentos '''
    contact = Contact(**kwargs)
    db.session.add(contact)
    db.session.commit()
    return contact


def get_contact(id):
    ''' Retorna un contacto a partir de un id'''
    contact = Contact.query.get(id)
    if contact:
        return contact
    else:
        return None


def get_all_contact():
    ''' Retorna todos los contactos en la db '''
    contacts = Contact.query.all()
    return contacts


def paginate_contacts(
        status=None,
        order='asc',
        sort='created_at',
        page_number=1):
    """
    Retorna de forma paginada los contactos.
    Si recibe un estado, filtra por este.
    Permite ordenar dinámicamente por columna y orden especificados.

    Args:
        status (bool): Filtra por estado (True/False) si se proporciona.
        order (str): Define el orden ('asc' o 'desc'). Por defecto, 'asc'.
        sort (str): Columna por la cual se ordena. Por defecto, 'created_at'.
        page_number (int): Página solicitada, por defecto 1.

    Returns:
        tuple: Lista de contactos en formato dict y el total de páginas.
    """
    query = Contact.query

    # Filtro por estado si se proporciona
    if status is not None:
        if status != 'all':
            query = query.filter(Contact.status == status)

    # Orden dinámico por columna y orden asc/desc
    order_func = asc if order.lower() == 'asc' else desc
    # Asegura que 'sort' sea válido
    sort_column = getattr(Contact, sort, Contact.created_at)
    query = query.order_by(order_func(sort_column))

    # Manejo de página
    if page_number < 1:
        page_number = 1
    pagination = query.paginate(page=page_number, per_page=25, error_out=False)

    # Formatear resultados
    contacts = [contact.to_dict() for contact in pagination.items]
    total_pages = pagination.pages

    return contacts, total_pages


def update_contact(id, **kwargs):
    ''' actualiza un contacto '''
    contact = Contact.query.get(id)
    if contact:
        for key, value in kwargs.items():
            if hasattr(contact, key):
                setattr(contact, key, value)
        contact.updated_at = datetime.utcnow()
        db.session.commit()
        return contact
    else:
        return None


def delete_contact(id):
    ''' elimina un contacto '''
    contact = Contact.query.get(id)
    if contact:
        db.session.delete(contact)
        db.session.commit()
        return True
    else:
        return False
