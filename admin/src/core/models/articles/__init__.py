from src.core.database import db
from sqlalchemy import asc, desc, or_
from datetime import datetime
from src.core.models.articles.article import Article


def create_article(**kwargs):
    '''crea un contenido a partir de los k argumentos pasados por parametro'''
    article = Article(**kwargs)
    db.session.add(article)
    db.session.commit()
    return article


def get_article(id):
    '''retorna el contenido con el id pasado por parametro'''
    article = Article.query.get(id)
    if article:
        return article
    else:
        return None


def get_article_dict(id):
    '''retorna el contenido con el id pasado por parametro en forma de diccionario'''
    article = Article.query.get(id)
    if article:
        return to_dict(article)
    else:
        return None


def get_all_article():
    '''retorna todos los contenidos en la db'''
    articles = Article.query.all()
    return articles


def get_all_article_dict():
    '''retorna todos los contenidos en la db en forma de diccionario'''
    articles = Article.query.all()
    articles_dict = [to_dict(article) for article in articles]
    return articles


def paginate_articles(
        autor=None,
        start_date=None,
        end_date=None,
        page_number=1):
    '''retorna de forma paginada los contenidos, si recibe fechas o un autor, la busqueda se filtra por estos'''
    from src.core.models.users.user import User

    query = Article.query.join(User, Article.user_id == User.id)

    if autor:
        query = query.filter(or_(
            User.alias.ilike(f'%{autor}%'),
        ))

    if start_date and end_date:
        query = query.filter(
            Article.published_at.between(
                start_date, end_date))
    elif start_date:
        query = query.filter(Article.published_at >= start_date)
    elif end_date:
        query = query.filter(Article.published_at <= end_date)

    query = query.filter(Article.status == "Publicado")
    query = query.order_by(desc(Article.published_at))

    if page_number < 1:
        page_number = 1
    pagination = query.paginate(page=page_number, per_page=25, error_out=False)

    articles = pagination.items
    total_pages = pagination.pages

    return articles, total_pages


def paginate_articles_dict(
        autor=None,
        start_date=None,
        end_date=None,
        page_number=1):
    '''retorna de forma paginada los contenidos como diccionarios, si recibe fechas o un autor, la busqueda se filtra por estos'''
    from src.core.models.users.user import User

    query = Article.query.join(User, Article.user_id == User.id)

    if autor:
        query = query.filter(or_(
            User.alias.ilike(f'%{autor}%'),
        ))

    if start_date and end_date:
        query = query.filter(
            Article.published_at.between(
                start_date, end_date))
    elif start_date:
        query = query.filter(Article.published_at >= start_date)
    elif end_date:
        query = query.filter(Article.published_at <= end_date)

    query = query.order_by(desc(Article.published_at))

    if page_number < 1:
        page_number = 1
    pagination = query.paginate(page=page_number, per_page=25, error_out=False)

    articles = pagination.items
    total_pages = pagination.pages

    articles_dict = [to_dict(article) for article in articles]

    return articles_dict, total_pages


def update_article(id, **kwargs):
    '''Obtiene el contenido a partir de la id pasada por parametro y actualiza sus datos a partir de los argumentos'''
    article = Article.query.get(id)
    if article:
        for key, value in kwargs.items():
            if hasattr(article, key):
                setattr(article, key, value)
        article.updated_at = datetime.utcnow()
        db.session.commit()
        return article
    else:
        return None


def delete_article(id):
    '''Elimina el contenido de la base de datos y lo elimina también de la lista de contenidos del usuario'''
    article = Article.query.get(id)
    if article:
        db.session.delete(article)
        db.session.commit()

        return True
    else:
        return False


def to_dict(article):
    '''Convierte el objeto articulo en un diccionario '''
    return {
        "id": article.id,
        "published_at": article.published_at.isoformat(),
        "created_at": article.created_at.isoformat(),
        "updated_at": article.updated_at.isoformat(),
        "title": article.title,
        "summary": article.summary,
        "status": article.status,
        "autor": article.user.alias if article.user else None,
        "user_id": article.user_id,
        "content": article.content
    }
