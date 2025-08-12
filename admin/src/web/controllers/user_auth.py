from flask import Blueprint, render_template, request, redirect, session, url_for, flash
from src.core.models.roles import get_role_name
from src.core.models.users import create_user, get_user_by_id_or_email, update_user, verify_password
from src.web.permissions import login_required
from src.web.handlers.flask_email import send_email
from src.core.models.users import get_random_password
user_auth_blueprint = Blueprint('user_auth', __name__)


@user_auth_blueprint.route('/iniciar_sesion', methods=['GET', 'POST'])
def iniciar_sesion():
    if 'authenticated' in session and session['authenticated']:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        mantener_sesion = request.form.get('mantener_sesion')

        user = get_user_by_id_or_email(email=email)
        if (user):
            if not user.status:
                error = 'Tu cuenta se encuentra desactivada. Por favor, contactarse con la administración.'
                flash(message=error, category='error')
                return render_template('/auth/login.html')
            if verify_password(user.password, password):
                session['user_id'] = user.id
                session['role'] = get_role_name(user.role_id)
                session['alias'] = user.alias
                session['email'] = user.email
                session['authenticated'] = True
                if mantener_sesion:
                    session.permanent = True
                return redirect(url_for('inicio'))
            else:
                error = 'Usuario o contraseña incorrectos.'
                flash(message=error, category='error')
                return render_template('/auth/login.html')
        else:
            error = 'Usuario o contraseña incorrectos.'
            flash(message=error, category='error')
            return render_template('/auth/login.html')
    return render_template('/auth/login.html')


@user_auth_blueprint.route('/registrarse', methods=['GET', 'POST'])
def registrarse():
    if 'authenticated' in session and session['authenticated']:
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        email = request.form.get('email')
        alias = request.form.get('alias')
        password = request.form.get('password')
        password2 = request.form.get('password2')

        if password != password2:
            error = 'Las contraseñas no coinciden'
            return render_template('/auth/register.html', error=error)

        email = email.lower()
        existing_user = create_user(alias, email, password)
        if existing_user is None:
            success = 'Usuario registrado exitosamente. Ahora puedes iniciar sesión.'
            flash(message=success, category='success')
            return render_template('auth/login.html')
        else:
            flash(message=existing_user, category='error')
            return render_template('/auth/register.html')
    return render_template('/auth/register.html')


@user_auth_blueprint.route('/cerrar_sesion')
@login_required
def cerrar_sesion():
    session.pop('user_id', None)
    session.pop('alias', None)
    session.pop('email', None)
    session.pop('authenticated', None)
    return redirect(url_for('inicio'))


@user_auth_blueprint.route('/perfil')
@login_required
def perfil():
    return render_template('profile.html')


@user_auth_blueprint.route('/recuperar_contraseña', methods=['GET', 'POST'])
def recuperar_contraseña():
    if request.method == 'GET':
        return render_template('/auth/password/reset_password.html')
    if request.method == 'POST':
        email = request.form.get('email')
        user = get_user_by_id_or_email(email=email)
        if user:
            password = get_random_password()
            update_user(user.id, password=password)
            send_email(
                receiver_email=user.email,
                subject='Recuperación de cuenta CEDICA',
                body=f'Se ha generado una contraseña aleatoria nueva para su cuenta: {password} \n Inicie sesión con ella y si quiere puede cambiarla desde su perfil.')
        success = 'Si existe una cuenta con el email ingresado, se enviará un correo con las instrucciones para recuperar tu contraseña.'
        flash(message=success, category='warning')
    return redirect(url_for('user_auth.iniciar_sesion'))


@user_auth_blueprint.route('/cambiar_contraseña', methods=['GET', 'POST'])
@login_required
def cambiar_contraseña():
    if request.method == 'GET':
        return render_template('/auth/password/change_password.html')

    if request.method == 'POST':
        current_password = request.form.get('old_password')
        new_password = request.form.get('password')
        new_password2 = request.form.get('password2')
        print(current_password, new_password, new_password2)
        if new_password != new_password2:
            error = 'Las contraseñas no coinciden'
            return render_template(
                '/auth/password/change_password.html', error=error)

        user = get_user_by_id_or_email(email=session['email'])
        if not verify_password(user.password, current_password):
            error = 'La contraseña actual es incorrecta'
            return render_template(
                '/auth/password/change_password.html', error=error)
        update_user(user.id, password=new_password)
        success = 'Contraseña actualizada correctamente'
        flash(message=success, category='success')
    return redirect(url_for('perfil'))
