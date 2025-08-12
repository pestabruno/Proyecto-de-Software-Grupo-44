from src.core.models.documents import get_document, get_file_name
from src.core.models.documents.document import Document
from sqlalchemy import asc, desc


def search_and_order(query_params, horse_id):
    '''Retorna los documentos de un caballo filtrados por x campos'''
    from src.core.models.horses.horse import Horse

    title_filter = query_params.get('title')
    document_type_filter = query_params.get('document_type')
    order_by = query_params.get('order_by', 'date')
    order_dir = query_params.get('order_dir', 'asc')

    query = Document.query.join(Document.horse).filter(Horse.id == horse_id)

    if title_filter:
        query = query.filter(Document.title.ilike(f"%{title_filter}%"))
    if document_type_filter:
        query = query.filter(Document.type == document_type_filter)
    if order_by == 'title':
        query = query.order_by(asc(Document.title)
                               if order_dir == 'asc' else desc(Document.title))
    elif order_by == 'date':
        query = query.order_by(
            asc(Document.created_at) if order_dir == 'asc' else desc(Document.created_at))

    documents = query.all()

    document_details = []
    for doc in documents:
        if doc.external_link:
            details = {
                'id': doc.id,
                'url': doc.url,
                'title': doc.title,
                'document_type': doc.type,
                'external_link': True,
                'file_name': get_file_name(doc.url),
                'last_modified': doc.created_at
            }
        else:
            minio_details = get_document(
                bucket_name="grupo44",
                file_name=get_file_name(
                    doc.url))
            if minio_details:
                details = {
                    'id': doc.id,
                    'url': doc.url,
                    'title': doc.title,
                    'document_type': doc.type,
                    'external_link': False,
                    'file_name': minio_details['file_name'],
                    'size': minio_details['size'],
                    'content_type': minio_details['content_type'],
                    'last_modified': doc.created_at
                }
            else:
                details = {
                    'id': doc.id,
                    'url': doc.url,
                    'document_type': doc.type,
                    'external_link': False,
                    'error': 'Error al obtener detalles del archivo desde MinIO'}
        document_details.append(details)

    return document_details
