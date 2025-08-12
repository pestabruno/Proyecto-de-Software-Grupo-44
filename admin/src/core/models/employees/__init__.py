from sqlalchemy import asc, desc, or_, and_
from src.core.database import db
from src.core.models.employees.employee import Employee
from src.core.models.employees.emergency_contact import get_emergency_contacts
from src.core.models.users.user import User
from datetime import datetime
from src.core.models.employees.professions import get_employee_professions
from src.core.models.employees.institution_jobs import get_employee_institution_job
from src.core.models.professions.profession import Profession
from src.core.models.institution_jobs.institution_job import InstitutionJob
from datetime import datetime
from src.core import validations


def create_employee(
        name,
        lastname,
        dni,
        address,
        locality,
        phone,
        email,
        start_date,
        end_date,
        insurance,
        affiliate_number,
        condition,
        active):
    try:
        """crea un empleado con los datos proporcionados a partir de la llave unica email, retorna un error o el empleado creado"""
        start_date = datetime.strptime(
            start_date, '%Y-%m-%d').date() if start_date else None
        end_date = datetime.strptime(
            end_date, '%Y-%m-%d').date() if end_date else None

        email_exists = Employee.query.filter(Employee.email == email).first()
        if email_exists:
            return None, "Ya existe un empleado con ese email"

        user_with_email = User.query.filter(User.email == email).first()
        if user_with_email:
            active = user_with_email.status

        if not validations.is_valid_name(name):
            return None, "El nombre contiene caracteres inválidos"

        if not validations.is_valid_name(lastname):
            return None, "El apellido contiene caracteres inválidos"

        if not validations.is_valid_dni(dni):
            return None, "El DNI contiene caracteres inválidos"

        new_employee = Employee(
            name=name,
            lastname=lastname,
            dni=dni,
            address=address,
            locality=locality,
            phone=phone,
            email=email,
            start_date=start_date,
            end_date=end_date,
            insurance=insurance,
            affiliate_number=affiliate_number,
            condition=condition,
            active=active,
            # Asignar el ID del usuario o None
            user_id=user_with_email.id if user_with_email else None
        )

        db.session.add(new_employee)
        db.session.commit()
        return new_employee, None

    except Exception as e:
        db.session.rollback()
        print(e.__str__())
        return None, "Error al crear el empleado"


def get_employee(id=None, email=None):
    '''Obtiene un empleado por su ID o email'''
    if id:
        return Employee.query.get(id)
    elif email:
        return Employee.query.filter(Employee.email == email).first()
    else:
        return None


def get_all_employee():
    """retorna una lista con todos los empleados"""
    employees = Employee.query.all()
    return employees


def get_all_employees_by_institution_job(jobs):
    """Retorna una lista con todos los empleados que tengan un puesto laboral dentro de la institución"""
    employees = (
        Employee.query.join(
            Employee.institution_jobs).filter(
            InstitutionJob.position.in_(jobs)).all())

    if not employees:
        return []

    return employees


def serialize_employee(employee):
    """Serializa un objeto Employee en un diccionario."""
    if not employee:  # Verifica que el objeto no sea None
        return {}

    try:
        return {
            'id': employee.id,
            'name': employee.name,
            'lastname': employee.lastname
        }
    except AttributeError as e:
        print(f"Error al serializar el empleado: {e}")
        return {}


def get_all_employees_by_profession(professions):
    """retrorna una lista con todos los empleados que tengan una profesión pasada por parametro"""
    employees = (
        Employee.query.join(
            Employee.professions).filter(
            Profession.name.in_(professions)).all())

    if not employees:
        return []

    return employees


def get_short_info(employee):
    """retorna un diccionario con la información básica de un empleado"""
    return {
        'id': employee.id,
        'name': employee.name,
        'lastname': employee.lastname
    }


def get_filtered_and_sorted_employees(
        page=1,
        query=None,
        per_page=25,
        sort=None,
        order='asc',
        job_id=None):
    """retorna una lista de empleados filtrados y ordenados en paginas y el total de paginas"""
    base_query = Employee.query

    if query:
        search_terms = query.split()

        if len(search_terms) == 1:
            search_pattern = f"%{search_terms[0]}%"
            base_query = base_query.filter(
                or_(
                    Employee.email.ilike(search_pattern),
                    Employee.name.ilike(search_pattern),
                    Employee.lastname.ilike(search_pattern),
                    Employee.dni.ilike(search_pattern)
                )
            )
        else:
            name_pattern = f"%{search_terms[0]}%"
            lastname_pattern = f"%{search_terms[1]}%"
            base_query = base_query.filter(
                and_(
                    Employee.name.ilike(name_pattern),
                    Employee.lastname.ilike(lastname_pattern)
                )
            )

    if job_id is not None:
        if job_id == 0:
            base_query = base_query.filter(Employee.institution_jobs is None)
        else:
            base_query = base_query.join(
                Employee.institution_jobs).filter(
                InstitutionJob.id == job_id)

    if sort == 'nombre':
        sort = 'name'
    elif sort == 'apellido':
        sort = 'lastname'
    elif sort == 'activo':
        sort = 'active'

    if sort and sort.strip():
        if hasattr(Employee, sort):
            sort_attr = getattr(Employee, sort)

            if order.lower() == 'desc':
                base_query = base_query.order_by(desc(sort_attr))
            else:
                base_query = base_query.order_by(sort_attr)

    if page < 1:
        page = 1

    pagination = base_query.paginate(
        page=page, per_page=per_page, error_out=False)
    employees = pagination.items
    total_pages = pagination.pages

    return employees, total_pages


def update_employee(id, **kwargs):
    '''Actualiza un empleado de la base de datos retorna mensaje de error si hay un error o none si se actualizo correctamente'''
    employee = Employee.query.get(id)

    if employee:
        if 'email' in kwargs:
            email_exists = Employee.query.filter(
                Employee.email == kwargs['email'],
                Employee.id != id).first()
            if email_exists:
                return "Ya existe un empleado con ese email"
            user = User.query.filter(User.email == kwargs['email']).first()
            if user:
                employee.user_id = user.id

        if 'name' in kwargs:
            if not validations.is_valid_name(kwargs['name']):
                return "El nombre contiene caracteres inválidos"
        if 'lastname' in kwargs:
            if not validations.is_valid_name(kwargs['lastname']):
                return "El apellido contiene caracteres inválidos"
        if 'dni' in kwargs:
            if not validations.is_valid_dni(kwargs['dni']):
                return "El DNI contiene caracteres inválidos"
        for key, value in kwargs.items():
            if hasattr(employee, key) and value is not None:
                if key in ['start_date', 'end_date']:
                    value = datetime.strptime(
                        value, '%Y-%m-%d').date() if value else None
                setattr(employee, key, value)
                if key in ['status']:
                    user = User.query.get(employee.user_id)
                    if user:
                        user.status = value
        employee.update_at = datetime.utcnow()
        db.session.commit()
        return None
    else:
        return "Empleado no encontrado"


def delete_employee(id):
    '''Elimina un empleado de la base de datos'''
    employee = Employee.query.get(id)
    if employee:
        db.session.delete(employee)
        db.session.commit()
        return True
    else:
        return False


def get_shortinfo_employee(employee):
    '''Obtiene la información básica de un empleado en un diccionario con las claves en español'''
    return {
        'id': employee.id,
        'nombre': employee.name,
        'apellido': employee.lastname,
        'dni': employee.dni,
        'email': employee.email,
        'telefóno': employee.phone,
        'activo': employee.active,
        'profesiones': get_employee_professions(employee.id),
        'puestos laborales': get_employee_institution_job(employee.id),
        'usuario': employee.user if employee.user else None,
    }


def get_fullinfo_employee(employee=None, id=None):
    '''Obtiene la información completa de un empleado en un diccionario con las claves en español'''
    if id:
        employee = Employee.query.get(id)

    return {
        'id': employee.id,
        'nombre': employee.name,
        'apellido': employee.lastname,
        'dni': employee.dni,
        'email': employee.email,
        'teléfono': employee.phone,
        'activo': employee.active,
        'dirección': employee.address,
        'localidad': employee.locality,
        'fecha de inicio': employee.start_date,
        'fecha de cese': employee.end_date if employee.end_date else None,
        'obra social': employee.insurance,
        'número de afiliado': employee.affiliate_number,
        'condición': employee.condition,
        'profesiones': get_employee_professions(
            employee.id),
        'trabajos dentro de la institución': get_employee_institution_job(
            employee.id),
        'contactos de emergencia': get_emergency_contacts(
            employee.id),
        'creado el': employee.created_at,
        'actualizado el': employee.updated_at,
        'documentos': [
            create_document_dict(doc) for doc in employee.documents],
    }


def create_document_dict(document):
    '''Retorna un diccionario con la información básica de un documento'''
    return {
        'id': document.id,
        'título': document.title,
        'tipo_id': document.document_type.id,
        'tipo': document.document_type.name,
        'url': document.url,
        'enlace_externo': document.external_link,
        'creado_el': document.created_at,
        'actualizado_el': document.updated_at
    }


def assign_profession(employee_id, profession_id):
    '''Asigna una profesión a un empleado'''
    employee = Employee.query.get(employee_id)
    profession = Profession.query.get(profession_id)

    if employee and profession:
        if profession not in employee.professions:
            employee.professions.append(profession)
            db.session.commit()
            return True
        else:
            return False
    return False


def unassign_profession(employee_id, profession_id):
    '''Desasigna una profesión de un empleado'''
    employee = Employee.query.get(employee_id)
    profession = Profession.query.get(profession_id)

    if employee and profession:
        if profession in employee.professions:
            employee.professions.remove(profession)
            db.session.commit()
            return True
        else:
            return False
    return False


def assign_institution_job(employee_id, institution_job_id):
    '''Asigna un puesto laboral dentro de la institución a un empleado'''
    employee = Employee.query.get(employee_id)
    institution_job = InstitutionJob.query.get(institution_job_id)

    if employee and institution_job:
        if institution_job not in employee.institution_jobs:
            employee.institution_jobs.append(institution_job)
            db.session.commit()
            return True
        else:
            return False
    return False


def unassign_institution_job(employee_id, institution_job_id):
    '''Desasigna un puesto laboral dentro de la institución de un empleado'''
    employee = Employee.query.get(employee_id)
    institution_job = InstitutionJob.query.get(institution_job_id)

    if employee and institution_job:
        if institution_job in employee.institution_jobs:
            employee.institution_jobs.remove(institution_job)
            db.session.commit()
            return True
        else:
            return False
    return False


def flip_status_employee(id):
    '''Cambia el estado de activo a inactivo y viceversa para un empleado y su usuario asociado.'''
    employee = Employee.query.get(id)

    if not employee:
        return False
    try:
        if employee.user:
            employee.user.status = not employee.user.status
        employee.active = not employee.active

        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        # Para registro de errores
        print(f"Error al cambiar el estado: {str(e)}")
        return False
