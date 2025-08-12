from io import BytesIO
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
import requests
from src.core.models.documents.document_type import get_document_types_by_names, get_document_type_by_id
from src.web.permissions import login_required, permission_required
from src.core.models.horses import create_horse, get_horse, search_horses, update_horse, delete_horse, assign_employee, unassign_employee
from src.core.models.employees import get_all_employees_by_institution_job
from src.core.models.documents import upload_document, delete_document, download_document, get_file_name, create_bd_document, delete_bd_document, get_bd_document
from src.core.models.horses.horses_documents import search_and_order
from src.core.validations import allowed_file, validate_horse_data
from src.web.handlers.paginator import get_config_pager

ecuestre_blueprint = Blueprint('ecuestre', __name__)


@ecuestre_blueprint.route('/ecuestre')
@login_required
@permission_required('ecuestre_index')
def ecuestre():
    '''Obtener los caballos, listarlos y paginarlos '''
    page = request.args.get('page', default=1, type=int)
    horses, total_pages = search_horses()

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    employees = get_all_employees_by_institution_job(
        ['Conductor', 'Entrenador de Caballos'])
    return render_template(
        'ecuestre.html',
        horses=horses,
        all_employees=employees,
        order_direction='asc',
        page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page)


@ecuestre_blueprint.route('/horses', methods=['POST'])
@login_required
@permission_required('ecuestre_new')
def create_horse_route():
    """Crear un caballo y guardarlo en la bd"""
    data = request.json
    try:
        validate_horse_data(data)
        horse = create_horse(**data)
        message = "El caballo fue creado con éxito"
        flash(message, 'success')
        return jsonify(horse), 201
    except ValueError as e:
        message = "Hubo un error al crear el caballo"
        flash(message, 'error')
        return jsonify({'error': str(e)}), 400


@ecuestre_blueprint.route('/horses/<int:id>', methods=['GET'])
@login_required
@permission_required('ecuestre_show')
def get_horse_route(id):
    ''' Obtener un caballo a partir de su id '''
    try:
        horse = get_horse(id)
        return jsonify(horse)
    except ValueError as e:
        message = "Hubo un error al obtener el caballo"
        flash(message, 'error')
        return redirect(url_for('ecuestre.ecuestre'))


@ecuestre_blueprint.route('/horses/search', methods=['GET'])
@login_required
@permission_required('ecuestre_index')
def search_horses_route():
    '''Obtener los caballos filtrados por distintos criterios'''
    name = request.args.get('name')
    ja = request.args.get('ja')
    page = request.args.get('page', default=1, type=int)
    order_by = request.args.get('order_by')
    order_direction = request.args.get('order_direction')
    horses, total_pages = search_horses(
        name=name, ja=ja, order_by=order_by, order_direction=order_direction, page_number=page)

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    employees = get_all_employees_by_institution_job(
        ['Conductor', 'Entrenador de Caballos'])
    return render_template(
        'ecuestre.html',
        horses=horses,
        all_employees=employees,
        order_direction=order_direction,
        page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page)


@ecuestre_blueprint.route('/horses/<int:id>', methods=['PUT'])
@login_required
@permission_required('ecuestre_update')
def update_horse_route(id):
    ''' Modifica al caballo a partir de su id y los datos ingresados en el modal'''
    data = request.json
    try:
        validate_horse_data(data)
        update_horse(id, **data)
        message = "Se modificó al caballo correctamente"
        flash(message, 'success')
        return jsonify({'success': True}), 200
    except ValueError as e:
        message = "Hubo un error al modificar al caballo"
        flash(message, 'error')
        return jsonify({'error': str(e)}), 400


@ecuestre_blueprint.route('/horses/<int:id>', methods=['DELETE'])
@login_required
@permission_required('ecuestre_destroy')
def delete_horse_route(id):
    '''Se elimina al caballo recibido por parametro'''
    try:
        success = delete_horse(id)
        message = "Se eliminó al caballo correctamente"
        flash(message, 'success')
        return jsonify({'success': success}), 200
    except ValueError as e:
        message = "Hubo un error al eliminar al caballo"
        flash(message, 'error')
        return jsonify({'error': str(e)}), 400


@ecuestre_blueprint.route('/ecuestre/manage-worker', methods=['POST'])
@login_required
@permission_required('ecuestre_update')
def manage_worker_route():
    data = request.json
    horse_id = data.get('horse_id')
    worker_id = data.get('worker_id')
    action = data.get('action')

    if not all([horse_id, worker_id, action]):
        return jsonify(
            {"success": False, "message": "Faltan datos requeridos"}), 400

    if action == 'assign':
        success = assign_employee(horse_id, worker_id)
        message = "Trabajador asignado con éxito" if success else "Error al asignar trabajador"
        flash(message, 'success' if success else 'error')
    elif action == 'unassign':
        success = unassign_employee(horse_id, worker_id)
        message = "Trabajador desasignado con éxito" if success else "Error al desasignar trabajador"
        flash(message, 'success' if success else 'error')
    else:
        message = "Acción no válida"
        flash(message, 'error')

    return jsonify({"success": success, "message": message})


@ecuestre_blueprint.route('/horses/<int:id>/documents', methods=['GET'])
@login_required
@permission_required('ecuestre_index')
def view_horse_documents(id):
    '''Obtener todos los documentos relacionados al caballo pasado por parametro'''
    horse = get_horse(id)

    document_names = [
        "Ficha General",
        "Planificación de Entrenamiento",
        "Informe de Evolución",
        "Carga de Imágenes",
        "Registro Veterinario"
    ]

    document_types = get_document_types_by_names(document_names)

    # Convierto el document types en un diccionario, de esta manera en el HTML puedo ingresar al nombre del tipo de documento
    # pasando por parametro el id que tengo en cada details

    document_type_dict = {
        doc_type.id: doc_type.name for doc_type in document_types}

    # Parametros a usar para la query en caso de haber busqueda
    query_params = {
        'title': request.args.get('title', ''),
        'document_type': request.args.get('document_type', ''),
        'order_by': request.args.get('order_by', 'date'),
        'order_dir': request.args.get('order_dir', 'asc')
    }

    document_details = search_and_order(query_params, id)

    return render_template(
        'ecuestre-documentacion.html',
        horse=horse,
        document_types=document_types,
        document_details=document_details,
        document_type_dict=document_type_dict,
        order_dir=request.args.get(
            'order_dir',
            'asc'))


@ecuestre_blueprint.route('/horses/documents/<int:document_id>/delete',
                          methods=['POST'])
@login_required
@permission_required('ecuestre_destroy')
def delete_horse_document(document_id):
    '''Elimina el documento ingresado por parametro, primero del miniO, luego de la bd'''
    horse_id = request.form.get('horse_id')

    document = get_bd_document(id=document_id)

    if not document:
        flash('Documento no encontrado.', 'error')
        return redirect(url_for('ecuestre.ecuestre'))

    # Eliminar el archivo de MinIO, verificando que no sea un link externo
    if not document.external_link:
        bucket_name = "grupo44"
        file_name = get_file_name(document.url)
        delete_document(bucket_name=bucket_name, file_name=file_name)

    # Eliminar el documento de la bd, en cualquiera de los dos casos se debe
    # borrar
    delete_bd_document(id=document_id)

    flash('Documento eliminado exitosamente.', 'success')

    return redirect(url_for('ecuestre.view_horse_documents', id=horse_id))


@ecuestre_blueprint.route('/horses/<int:id>/documents', methods=['POST'])
@login_required
@permission_required('ecuestre_new')
def upload_horse_document(id):
    '''Sube el archivo a miniO si es efectivamente uno, luego se guarda en la bd sin importar el tipo(enlace o archivo)'''
    horse = get_horse(id)

    if not horse:
        flash('Caballo no encontrado.', 'error')
        return redirect(url_for('ecuestre.ecuestre'))

    document_type_id = request.form.get('document_type')
    file = request.files.get('file')
    external_link = request.form.get('external_link')
    title = request.form.get('title')

    tipo = get_document_type_by_id(document_type_id)

    is_external = False

    # Validación de archivo y enlace externo
    if not file and not external_link:
        flash('Debe proporcionar un archivo o un enlace externo.', 'error')
        return redirect(url_for('ecuestre.view_horse_documents', id=id))

    if file and external_link:
        flash('Debe proporcionar un archivo o un enlace externo.', 'error')
        return redirect(url_for('ecuestre.view_horse_documents', id=id))

    if file:
        filename = file.filename
        if filename == '':
            flash('No se ha seleccionado un archivo.', 'error')
            return redirect(url_for('ecuestre.view_horse_documents', id=id))

        if allowed_file(
                file.filename):  # Verifico que el archivo sea alguno de los formatos permitidos
            try:
                url = upload_document(
                    name=horse['name'], file=file, document_type=tipo)
            except Exception as e:
                flash(f'Error al subir el archivo: {str(e)}', 'error')
                return redirect(
                    url_for(
                        'ecuestre.view_horse_documents',
                        id=id))
        else:
            flash(
                'Formato de archivo no permitido. Solo se permiten PDF, DOC, XLS, JPEG.',
                'error')
            return redirect(url_for('ecuestre.view_horse_documents', id=id))
    else:
        url = external_link  # Si no hay archivo, usamos el enlace externo
        is_external = True

    # Crear el documento en la base de datos y asociarlo al caballo
    try:
        create_bd_document(
            file_url=url,
            document_type_id=document_type_id,
            horse=horse,
            is_external=is_external,
            title=title)
        flash('Documento subido con éxito.', 'success')
    except Exception as e:
        flash(
            f'Error al guardar el documento en la base de datos: {
                str(e)}', 'error')

    return redirect(url_for('ecuestre.view_horse_documents', id=id))


@ecuestre_blueprint.route(
    '/horses/documents/<int:document_id>/download',
    methods=['GET'])
@login_required
@permission_required('ecuestre_show')
def download_horse_document(document_id):
    '''Obtiene el documento en caso de ser un archivo y lo retorna, redirecciona a la url en caso de ser externo'''
    document = get_bd_document(id=document_id)
    if not document:
        flash('Documento no encontrado.', 'error')
        return redirect(url_for('ecuestre.ecuestre'))

    if document.external_link:
        return redirect(document.url)
    else:
        bucket_name = "grupo44"
        file_name = get_file_name(document.url)
        archivo = download_document(
            bucket_name=bucket_name,
            file_name=file_name)

        response = requests.get(archivo)

        if response.status_code != 200:
            return redirect(archivo)
        file_data = BytesIO(response.content)
        return send_file(file_data, as_attachment=True,
                         download_name=file_name,
                         mimetype='application/octet-stream')


@ecuestre_blueprint.route('/ecuestre/horse-employees', methods=['GET'])
@login_required
@permission_required('ecuestre_show')
def get_employees_from_horse():
    id = request.args.get('horse_id')
    horse = get_horse(id)
    employees = get_all_employees_by_institution_job(
        ['Conductor', 'Entrenador de Caballos'])

    return jsonify({
        'horse': {
            'id': horse['id'],
            'name': horse['name'],
            'employees': horse['employees']
        },
        'all_employees': [{
            'id': e.id,
            'name': e.name,
            'lastname': e.lastname,
            'position': e.condition
        } for e in employees]
    })
