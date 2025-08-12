from functools import wraps
from flask import session, redirect, url_for, flash
from src.core.models.roles import get_permissions_for_role


def permission_required(permission):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Verificar si el usuario está autenticado
            if 'authenticated' not in session or not session['authenticated']:
                flash('Por favor, inicie sesión primero.', 'error')
                return redirect(url_for('user_auth.iniciar_sesion'))

            # Verificar si el usuario tiene el permiso adecuado
            user_role = session.get('role', None)
            if user_role:
                # Aquí deberías hacer una consulta para obtener los permisos
                # del rol del usuario
                user_permissions = get_permissions_for_role(user_role)

                if permission not in user_permissions:
                    flash(
                        'No tienes permiso para acceder a esta sección.',
                        'error')
                    return redirect(url_for('inicio'))

            else:
                flash('No tienes permiso para acceder a esta sección.', 'error')
                return redirect(url_for('inicio'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Verificar si el usuario está autenticado
        if 'authenticated' not in session or not session['authenticated']:
            flash('Por favor, inicie sesión primero.', 'error')
            return redirect(url_for('user_auth.iniciar_sesion'))
        return f(*args, **kwargs)
    return decorated_function
