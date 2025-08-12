from src.core import validations
from src.core.models.employees.emergency_contact.emergency_contact import EmergencyContact
from src.core.database import db


def get_emergency_contacts(employee_id):
    """retorna una lista con los contactos de emergencia del empleado"""
    emergency_contacts = EmergencyContact.query.filter(
        EmergencyContact.employee_id == employee_id).all()
    return emergency_contacts


def get_emergency_contacts_jya(jya_id):
    """retorna una lista con los contactos de emergencia del empleado"""
    emergency_contacts = EmergencyContact.query.filter(
        EmergencyContact.jya_id == jya_id).all()
    return emergency_contacts


def get_emergency_contacts_string(employee_id):
    """retorna una lista con los contactos de emergencia del empleado en formato string"""
    emergency_contacts = get_emergency_contacts(employee_id)
    contacts = []
    for contact in emergency_contacts:
        contacts.append(
            contact.name +
            ": " +
            contact.phone +
            "- " +
            contact.relationship)
    return contacts


def create_emergency_contact(
        employee_id,
        name=None,
        phone=None,
        relationship=None):
    from src.core.models.employees.employee import Employee
    """Crea un contacto de emergencia en la base de datos para un empleado, retorna en una tupla (el contacto creado, None) si se creó correctamente, (None, mensaje de error) si no se pudo crear"""
    try:
        employee = Employee.query.get(employee_id)
        if employee:
            if not validations.is_valid_name(name):
                return None, "El nombre contiene caracteres inválidos"
            if not validations.is_valid_name(relationship):
                return None, "La relación contiene caracteres inválidos"
            if not validations.is_valid_phone(phone):
                return None, "El teléfono contiene caracteres inválidos"
            new_contact = EmergencyContact(
                name=name,
                phone=phone,
                relationship=relationship,
                employee_id=employee_id
            )
            db.session.add(new_contact)
            db.session.commit()
            return new_contact, None
        else:
            return None, "Empleado no encontrado"
    except Exception as e:
        db.session.rollback()
        return None, "Error al crear el contacto de emergencia"


def delete_emergency_contact(id):
    '''Elimina el contacto de emergencia con el id proporcionado de la base de datos, retorna True si se eliminó correctamente, False si no se encontró el contacto'''
    contact = EmergencyContact.query.get(id)
    if contact:
        db.session.delete(contact)
        db.session.commit()
        return True
    else:
        return False


def update_emergency_contact(
        id,
        name=None,
        lastname=None,
        phone=None,
        relationship=None):
    '''Actualiza un contacto de emergencia de la base de datos, retorna True si se actualizó correctamente, False si no se encontró el contacto'''
    contact = EmergencyContact.query.get(id)
    if contact:
        if name:
            contact.name = name
        if lastname:
            contact.lastname = lastname
        if phone:
            contact.phone = phone
        if relationship:
            contact.relationship = relationship
        db.session.commit()
        return True
    else:
        return False
