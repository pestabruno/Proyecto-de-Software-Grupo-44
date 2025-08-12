from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, session
from sqlalchemy.exc import SQLAlchemyError
from src.core.models.articles import paginate_articles_dict, create_article, delete_article, update_article, get_article_dict
from src.core.database import db
from src.web.permissions import login_required, permission_required
from src.core.validations import validate_article_data, between_validate_dates
from src.web.handlers.paginator import get_config_pager
from src.core.models.users import get_all_users
from datetime import datetime

articles_blueprint = Blueprint('articles', __name__)


@articles_blueprint.route('/articulos')
@login_required
@permission_required('articles_index')
def articulos():
    """Obtiene todos los artículos, los pagina y los retorna"""

    autor = request.args.get('autor')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    page = request.args.get('page', default=1, type=int)

    if start_date or end_date:
        errors = between_validate_dates(start_date, end_date)
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('articles.articulos'))

    articles, total_pages = paginate_articles_dict(
        autor, start_date, end_date, page)
    users = get_all_users()

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    return render_template(
        'articles.html',
        articles=articles,
        page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page,
        users=users
    )


@articles_blueprint.route('/articulos/nuevo', methods=['POST'])
@login_required
@permission_required('articles_new')
def nuevo_articulo():
    """Crea un nuevo artículo"""
    data = request.json
    data['user_id'] = session.get('user_id')
    try:
        validate_article_data(data)
        create_article(**data)
        flash("Artículo creado con éxito.", "success")
    except ValueError as e:
        flash(str(e), "error")
    except SQLAlchemyError:
        flash("Error al guardar el artículo.", "error")

    return jsonify('success')


@articles_blueprint.route('/articulos/<int:id>', methods=['GET'])
@login_required
@permission_required('articles_show')
def ver_articulo(id):
    """Obtiene un artículo por su ID"""
    try:
        article = get_article_dict(id)
        if article:
            return jsonify(article)
        else:
            flash("Artículo no encontrado.", "error")
    except SQLAlchemyError:
        flash("Error al obtener el artículo.", "error")
    return redirect(url_for('articles.articulos'))


@articles_blueprint.route('/articulos/<int:id>/editar', methods=['PUT'])
@login_required
@permission_required('articles_update')
def editar_articulo(id):
    """Edita un artículo por su ID"""
    data = request.json
    existing_article = get_article_dict(id)
    data['user_id'] = existing_article['user_id']
    try:
        validate_article_data(data)
        updated_article = update_article(id, **data)
        if updated_article:
            flash("Artículo actualizado con éxito.", "success")
        else:
            flash("Artículo no encontrado.", "error")
    except ValueError as e:
        flash(str(e), "error")
    except SQLAlchemyError:
        flash("Error al actualizar el artículo.", "error")

    return jsonify('success')


@articles_blueprint.route('/articulos/<int:id>/eliminar', methods=['POST'])
@login_required
@permission_required('articles_destroy')
def eliminar_articulo(id):
    """Elimina un artículo por su ID"""
    try:
        if delete_article(id):
            flash("Artículo eliminado con éxito.", "success")
            return {"success": True,
                    "message": "Artículo eliminado con éxito."}, 200
        else:
            flash("Artículo no encontrado.", "error")
            return {"success": False, "message": "Artículo no encontrado."}, 404
    except SQLAlchemyError as e:
        flash("Error al eliminar el artículo.", "error")
        return {"success": False, "message": "Error al eliminar el artículo."}, 500
