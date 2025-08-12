from flask import Blueprint, render_template, request, redirect, session, url_for, flash, current_app

import requests
from src.core.models.users import get_random_password, get_user_by_id_or_email, create_user, send_welcome_email
from src.core.models.roles import get_role_name

google_auth_blueprint = Blueprint('google_auth', __name__)


@google_auth_blueprint.route('/google_login')
def google_login():
    client = current_app.client
    google_provider_cfg = requests.get(
        current_app.config["GOOGLE_DISCOVERY_URL"]).json()
    authorization_endpoint = google_provider_cfg["authorization_endpoint"]

    request_uri = client.prepare_request_uri(
        authorization_endpoint,
        redirect_uri=url_for("google_auth.google_callback", _external=True),
        scope=["openid", "email", "profile"],
    )
    return redirect(request_uri)


@google_auth_blueprint.route("/google/callback")
def google_callback():
    client = current_app.client

    # Obtener el código de autorización de Google
    code = request.args.get("code")

    # Intercambiar el código por un token
    google_provider_cfg = requests.get(
        current_app.config["GOOGLE_DISCOVERY_URL"]).json()
    token_endpoint = google_provider_cfg["token_endpoint"]

    token_url, headers, body = client.prepare_token_request(
        token_endpoint,
        authorization_response=request.url,
        redirect_url=url_for("google_auth.google_callback", _external=True),
        code=code,
    )
    token_response = requests.post(
        token_url,
        headers=headers,
        data=body,
        auth=(
            current_app.config["GOOGLE_CLIENT_ID"],
            current_app.config["GOOGLE_CLIENT_SECRET"]),
    )
    client.parse_request_body_response(token_response.text)

    # Obtener información del usuario
    userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
    uri, headers, body = client.add_token(userinfo_endpoint)
    userinfo_response = requests.get(uri, headers=headers, data=body).json()

    # Verificar que el usuario tenga un email verificado
    if not userinfo_response.get("email_verified"):
        flash("El email de Google no está verificado", "error")
        return redirect(url_for("index"))

    email = userinfo_response["email"]
    name = userinfo_response.get("given_name", "")
    last_name = userinfo_response.get("family_name", "")
    # get user by email if exist then login else create new user with the
    # google data
    user = get_user_by_id_or_email(email=email)
    if user:
        if not user.status:
            flash(
                "Tu cuenta esta desactivada, contacta al administrador para activarla",
                "error")
            return redirect(url_for('inicio'))
        # Si el usuario existe, iniciar sesión
        session['user_id'] = user.id
        session['role'] = get_role_name(user.role_id)
        session['alias'] = user.alias
        session['email'] = user.email
        session['authenticated'] = True
        flash(f"¡Bienvenido de nuevo, {user.alias}!", "success")
    else:
        password = get_random_password()
        fullname = (name + " " + last_name)
        error = create_user(
            alias=fullname,
            email=email,
            password=password,
            active=True)
        if not error:
            user = get_user_by_id_or_email(email=email)
            session['user_id'] = user.id
            session['role'] = get_role_name(user.role_id)
            session['alias'] = user.alias
            session['email'] = user.email
            session['authenticated'] = True
            # send email with password and welcome in spanish and a link of one
            # use to change de password if the user want
            send_welcome_email(fullname, email, password)
            flash("Cuenta creada exitosamente con Google. Se envió tu contraseña de CEDICA a tu direccion email de google, puedes entrar con esa contraseña o con google a cuenta.", "success")
        else:
            flash(error, "error")
    return redirect(url_for('inicio'))
