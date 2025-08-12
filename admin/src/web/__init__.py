from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from src.web.handlers import error
from src.web.config import config
from src.core import database, seeds
import re
from flask_cors import CORS
from flask_migrate import Migrate
from src.web.permissions import login_required, permission_required
from src.web.controllers.team import team_blueprint
from src.web.controllers.user_admin import user_admin_blueprint
from src.web.controllers.user_auth import user_auth_blueprint
from src.web.controllers.payments import payments_blueprint
from src.web.controllers.ecuestre import ecuestre_blueprint
from src.web.controllers.jya import jya_blueprint
from src.web.controllers.charges import charges_blueprint
from src.web.controllers.articles import articles_blueprint
from src.web.api.articles import articles_api_blueprint
from src.web.api.contacts import contact_api_blueprint
from src.web.controllers.google_auth import google_auth_blueprint
from src.web.controllers.reports import reports_blueprint
from src.web.controllers.contacts import contacts_blueprint
from src.web.storage import storage
from src.web.handlers.frontend_permission import user_has_permission
from oauthlib.oauth2 import WebApplicationClient

import logging


def create_app(env="development", static_folder='../../static'):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    storage.init_app(app)

    handler = logging.StreamHandler()  # Enviar logs a la consola (stdout)
    # Ajusta el nivel de log (DEBUG, INFO, WARNING, etc.)
    handler.setLevel(logging.DEBUG)

    # Puedes configurar el formato de los mensajes de log
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)

    # Asigna el handler al logger de Flask
    app.logger.addHandler(handler)

    # Configura el nivel de logging global
    app.logger.setLevel(logging.DEBUG)

    database.init_db(app)
    migrate = Migrate(app, database.db)
    # HABILITAR CORS
    CORS(app)

    app.client = WebApplicationClient(app.config["GOOGLE_CLIENT_ID"])

    @app.route('/')
    def inicio():
        return render_template('home.html')

    @app.route('/profile')
    @login_required
    def perfil():
        from src.core.models.users import get_user_by_id_or_email
        from src.core.models.roles import get_role_name
        user_id = session.get('user_id')
        user = get_user_by_id_or_email(id=user_id)
        rol = get_role_name(user.role_id)
        return render_template('profile.html', user=user, role=rol)

    # Controladores
    app.register_blueprint(user_auth_blueprint)
    app.register_blueprint(user_admin_blueprint)
    app.register_blueprint(team_blueprint)
    app.register_blueprint(google_auth_blueprint)
    app.register_blueprint(payments_blueprint)
    app.register_blueprint(ecuestre_blueprint)
    app.register_blueprint(jya_blueprint)
    app.register_blueprint(charges_blueprint)
    app.register_blueprint(articles_blueprint)
    app.register_blueprint(reports_blueprint)
    app.register_blueprint(contacts_blueprint)
    # Errores
    app.register_error_handler(404, error.error_not_found)
    app.register_error_handler(403, error.error_forbidden)
    app.register_error_handler(500, error.error_internal_server)
    app.register_error_handler(405, error.error_method_not_allowed)
    app.register_error_handler(400, error.error_bad_request)
    # Apis
    app.register_blueprint(articles_api_blueprint)
    app.register_blueprint(contact_api_blueprint)

    @app.template_filter('pascalcase')
    def pascal_case(s):
        return re.sub(
            r'(?<!^)(?=[A-Z])',
            ' ',
            ''.join(
                word.capitalize() for word in s.split()))

    @app.context_processor
    def inject_permissions():
        return dict(has_permission=user_has_permission)

    app.jinja_env.filters['pascalcase'] = pascal_case

    @app.cli.command('seed_db')
    def seed_db():
        seeds.run_seeds()

    @app.cli.command('reset_db')
    def resetdb():
        database.reset_db()

    return app
