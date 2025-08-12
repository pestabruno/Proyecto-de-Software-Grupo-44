from src.core.models.documents.document_type.document_type import DocumentType


def get_document_types_by_names(document_names):
    "retorna todos los tipos de documentos a partir de un arreglo recibido por parametro"
    return DocumentType.query.filter(
        DocumentType.name.in_(document_names)).all()


def get_documenttype_by_name(name):
    "retorna el tipo de documento a partir del nombre recibido por parametro"
    return DocumentType.query.filter_by(name=name).first()


def get_documenttype_name_by_id(id):
    '''retorna el nombre del tipo de documento a partir de la id pasada por parametro'''
    document_type = DocumentType.query.get(id)
    return document_type.name


def get_document_type_by_id(id):
    '''retorna el tipo de documento a partir de la id pasada por parametro'''
    document_type = DocumentType.query.get(id)
    return document_type
