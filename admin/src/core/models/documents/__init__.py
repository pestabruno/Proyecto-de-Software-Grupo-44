from datetime import datetime

from src.core.models.documents.document import Document
from src.core.database import db
from flask import current_app
import os
import tempfile
import re


def get_document(bucket_name="grupo44", file_name=None):
    '''Retorna de miniO un archivo del bucket enviado por parametro y el nombre del archivo'''
    client = current_app.storage

    try:
        response = client.stat_object(bucket_name, file_name)
        return {
            "file_name": file_name,
            "size": response.size,
            "content_type": response.content_type,
            "last_modified": response.last_modified,
        }
    except Exception as e:
        print(f"Error al obtener el documento: {str(e)}")
        return None


def upload_document(name, file, document_type):
    '''Crea una url a partir de los parametros enviados, luego guarda el archivo en miniO, por ultimo retorna la url'''
    if file:
        bucket_name = "grupo44"

        sanitized_document_type = sanitize_filename(document_type.name)
        sanitized_horse_name = sanitize_filename(name)

        file_name = f"{sanitized_horse_name}_{sanitized_document_type}_{
            sanitize_filename(
                file.filename)}"

        content_type = file.content_type

        client = current_app.storage

        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file_path = temp_file.name
            file.save(temp_file_path)

        client.fput_object(
            bucket_name,
            file_name,
            temp_file_path,
            content_type
        )

        os.remove(temp_file.name)

        file_url = f"/{bucket_name}/{file_name}"

        return file_url


def download_document(bucket_name="grupo44", file_name=None):
    '''Retorna un archivo a partir de los datos enviados por parametro'''
    client = current_app.storage
    return client.presigned_get_object(bucket_name, file_name)


def delete_document(bucket_name="grupo44", file_name=None):
    '''Remueve un archivo dentro de miniO a partir de los datos enviados por parametro '''
    client = current_app.storage
    client.remove_object(bucket_name, file_name)


def create_bd_document(
        file_url,
        document_type_id,
        horse=None,
        employee=None,
        jya=None,
        is_external=False,
        title=None):
    '''Crea la representación de un archivo dentro de la base de datos y lo asigna al caballo/empleado/jya del parametro'''
    from src.core.models.horses.horse import Horse
    from src.core.models.employees.employee import Employee
    from src.core.models.jya.jya import JyA

    new_document = Document(
        title=title,
        url=file_url,
        type=document_type_id,
        external_link=is_external
    )

    if horse:
        caballo = Horse.query.get(horse['id'])
        caballo.documents.append(new_document)
    if employee:
        employee.documents.append(new_document)
    if jya:
        jya_Data = JyA.query.get(jya['id'])
        jya_Data.documents.append(new_document)

    db.session.add(new_document)
    db.session.commit()

    return new_document


def delete_bd_document(id):
    '''Obtiene el documento a partir del id pasado por parametro, elimina la relacion y luego elimina el documento de la bd '''
    document = Document.query.get(id)
    document.horse.clear()
    document.employee.clear()
    db.session.delete(document)
    db.session.commit()


def update_bd_document(
        id,
        title=None,
        document_type_id=None,
        url=None,
        external_link=None,
        created_at=None,
        updated_at=datetime.utcnow(),
        horse=None,
        employee=None):
    '''Obtiene el documento y lo actualiza a partir de los parametros recibidos'''
    from src.core.models.employees.employee import Employee
    from src.core.models.horses.horse import Horse

    document = Document.query.get(id)
    if title:
        document.title = title
    if document_type_id:
        document.type = document_type_id
    if url:
        document.url = url
    if external_link:
        document.external_link = external_link
    if created_at:
        document.created_at = created_at
    if updated_at:
        document.updated_at = updated_at
    if horse:
        caballo = Horse.query.get(horse['id'])
        caballo.documents.append(document)
    if employee:
        empleado = Employee.query.get(employee['id'])
        empleado.documents.append(document)
    db.session.commit()


def get_bd_document(id):
    '''Retorna el documento a partir del id pasado por parametro'''
    return Document.query.get(id)


def get_file_name(url):
    '''Retorna el nombre del archivo a partir de la URL pasada por parametro'''
    return url.split("/")[-1]


def sanitize_filename(filename):
    "Retorna el nombre del archivo sin caracteres especiales no aceptados por miniO"
    sanitized_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
    return sanitized_name
