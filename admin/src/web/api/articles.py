from flask import Blueprint, request, jsonify
from datetime import datetime
from src.core.models.articles import paginate_articles, get_article
from src.web.schemes.article import articles_schema, article_schema
from src.core.models.users import get_user_by_id_or_email



#Solo para el deploy 

articles_api_blueprint = Blueprint(
    'articles_api',
    __name__,
    url_prefix="/api/articles")


@articles_api_blueprint.get("/")
def index():
    """ retorna un listado de articulos paginados """
    autor = request.args.get('author')
    published_from = request.args.get('published_from')
    published_to = request.args.get('published_to')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 25, type=int)

    start_date = None
    end_date = None

    if published_from:
        try:
            start_date = datetime.strptime(published_from, '%Y-%m-%d')
        except ValueError:
            return jsonify(
                {"error": "Invalid date format for 'published_from'"}), 400
    if published_to:
        try:
            end_date = datetime.strptime(published_to, '%Y-%m-%d')
        except ValueError:
            return jsonify(
                {"error": "Invalid date format for 'published_to'"}), 400

    articles, total_pages = paginate_articles(
        autor=autor, start_date=start_date, end_date=end_date, page_number=page)

    articles_data = articles_schema.dump(articles)

    return jsonify({
        "status": "success",
        "data": articles_data,
        "total_pages": total_pages,
        "page": page,
        "per_page": per_page
    }), 200

@articles_api_blueprint.get("/<int:id>")
def get_article_route(id):

    """retorna el articulo a partir de su id que se obtiene por parametro"""

    article = get_article(id)
    if not article:
        return jsonify({"error": "El articulo no fue encontrado"}), 404

    user = get_user_by_id_or_email(article.user_id)
    if not user:
        return jsonify(
            {"error": "Usuario asociado al articulo no encontrado"}), 404

    return jsonify({
        "status": "success",
        "data": article_schema.dump(article),
        "autor": user.alias
    }), 200
