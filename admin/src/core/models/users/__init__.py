import random
import re
import string
from sqlalchemy import asc, desc, or_
from src.core.models.roles.role import Role
from src.core.database import db
from src.core.models.users.user import User
from src.core.models.employees.employee import Employee
from flask import jsonify
import bcrypt
from datetime import datetime

from src.web.handlers.flask_email import send_email


def create_user(alias, email, password, role_id=5, active=True):
    """crea un usuario con los datos proporcionados a partir de la llave unica email, retorna un error o None si se creo correctamente"""
    email = email.lower()
    user = User.query.filter(User.email == email).first()
    if (user):
        return 'El correo ya está registrado.'
    if not password_validate(password):
        return 'La contraseña tiene que tener 6 caracteres, al menos una mayuscula y un numero.'

    hashed_password = hash_password(password)
    employee = Employee.query.filter(Employee.email == email).first()
    if employee:
        employee.user_id = user.id
        active = employee.active
    user = User(
        alias=alias,
        email=email,
        password=hashed_password,
        role_id=role_id,
        status=active)
    db.session.add(user)

    db.session.commit()

    return None


def get_user_by_id_or_email(id=None, email=None):
    """obtiene un usuario a partir de su id o email, si se envian ambos parametros toma el id, si no encuentra usuario retorna None"""
    user = None
    email = email.lower() if email else None
    if id:
        user = User.query.get(id)
    elif email:
        user = User.query.filter(User.email == email).first()
    return user


def get_users():
    """retorna todos los usuarios en un json, devuelve id, alias, email, status y role_id"""
    users = User.query.all()
    return jsonify([{'id': user.id,
                     'alias': user.alias,
                     'email': user.email,
                     'status': user.status,
                     'role_id': user.role_id} for user in users])


def get_all_users():
    """retorna todos los usuarios en un json, devuelve id, alias, email, status y role_id"""
    users = User.query.all()
    return [get_fullinfo_user(user) for user in users]


def get_filtered_and_sorted_users(
        page=1,
        query=None,
        per_page=25,
        sort=None,
        order='asc',
        role_id=None):
    '''Obtiene todos los usuarios filtrados y ordenados exceptuando a los que tienen el rol "System Admin", devuelve la lista con los usuarios y el total de paginas'''
    base_query = User.query.join(Role).filter(Role.name != 'System Admin')

    if query:
        search_pattern = f"%{query}%"
        base_query = base_query.filter(
            or_(
                User.email.ilike(search_pattern),
                User.alias.ilike(search_pattern)
            )
        )

    if role_id is not None:
        if role_id == 0:
            base_query = base_query.filter(User.role is None)
        else:
            base_query = base_query.filter(Role.id == role_id)

    if sort == 'activo':
        sort = 'status'
    if sort and sort.strip():
        if hasattr(User, sort):
            sort_attr = getattr(User, sort)
            if order.lower() == 'desc':
                base_query = base_query.order_by(desc(sort_attr))
            else:
                base_query = base_query.order_by(sort_attr)

    if page < 1:
        page = 1

    pagination = base_query.paginate(
        page=page, per_page=per_page, error_out=False)

    users = pagination.items
    total_pages = pagination.pages

    return users, total_pages


def update_user(
        id,
        alias=None,
        email=None,
        status=None,
        password=None,
        role_id=None):
    """actualiza un usuario con los datos proporcionados, retorna un error o None si se actualizo correctamente"""
    try:
        user = User.query.get(id)
        if not user:
            return 'El usuario no existe'
        email = email.lower() if email else None
        if email is not None and email != user.email:
            user_email = User.query.filter(User.email == email).first()
            if user_email:
                return 'El correo ya está registrado.'
            user.email = email

        if alias is not None:
            user.alias = alias
        if status is not None:
            user.status = status
            employee = Employee.query.filter(Employee.user_id == id).first()
            if employee:
                employee.active = status
        if password is not None:
            hashed_password = hash_password(password)
            user.password = hashed_password
        if role_id is not None:
            user.role_id = role_id

        user.updated_at = datetime.utcnow()

        db.session.commit()
        return None
    except SQLAlchemyError as e:  # type: ignore
        db.session.rollback()
        return f'Error al actualizar el usuario: {str(e)}'


def delete_user(id):
    """elimina de la base de datos al usuario con el id proporcionado, retorna True si se elimino correctamente, False si no se encontro el usuario"""
    user = User.query.get(id)
    if user:
        db.session.delete(user)
        db.session.commit()
        return True
    else:
        return False


def hash_password(password):
    """hashea la contraseña proporcionada y retorna el hash"""
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed_password


def verify_password(stored_password_hash, provided_password):
    """compara la contraseña proporcionada con el hash almacenado, retorna True si coinciden, False si no"""
    return bcrypt.checkpw(
        provided_password.encode('utf-8'),
        stored_password_hash)


def password_validate(password):
    """valida que la contraseña proporcionada tenga 6 caracteres o mas y al menos un numero, retorna True si es valida, False sino"""
    if len(password) < 6:
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True


def get_fullinfo_user(user):
    """retorna un diccionario con la informacion completa de un usuario"""
    return {
        'id': user.id,
        'alias': user.alias,
        'email': user.email,
        'activo': user.status,
        'role_id': user.role_id,
        'rol': Role.query.get(
            user.role_id).name if user.role_id else None,
        'employee_id': Employee.query.filter(
            Employee.user_id == user.id).first().id if Employee.query.filter(
                Employee.user_id == user.id).first() else None}


def flip_status_user(id):
    """cambia el estado del usuario con el id proporcionado, retorna el usuario si se cambio correctamente, None si no se encontro el usuario"""
    user = User.query.get(id)
    if user:
        user.status = not user.status
        employee = Employee.query.filter(Employee.user_id == id).first()
        if employee:
            employee.active = user.status
        db.session.commit()
        return user
    return None


def get_random_password():
    """Genera una contraseña aleatoria de 8 caracteres con al menos una mayúscula y un número."""
    # Garantiza al menos una letra mayúscula y un número
    uppercase = random.choice(string.ascii_uppercase)
    digit = random.choice(string.digits)
    # Genera los caracteres restantes
    other_chars = random.choices(string.ascii_letters + string.digits, k=6)
    # Combina los caracteres y los mezcla
    password_list = [uppercase, digit] + other_chars
    random.shuffle(password_list)
    # Devuelve la contraseña como un string
    return ''.join(password_list)


def send_welcome_email(name, email, password):
    """envia un correo de bienvenida al email proporcionado con la contraseña generada cuando se crea una cuenta con google"""
    subject = "Cuenta creada exitosamente en CEDICA"
    body = f"Hola {name},\n\nTu cuenta ha sido creada exitosamente en CEDICA.\nTu contraseña es: {password}\n\nSi deseas cambiarla, puedes hacerlo desde la pagina de CEDICA!\n\n¡Bienvenido!"
    send_email(email, subject, body)
