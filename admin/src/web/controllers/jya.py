from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
from src.web.permissions import login_required, permission_required
from src.core.models.jya import search_jya, create_jya, get_jya, update_jya, delete_jya, assign_school, has_school
from src.core.models.family_member import create_fmember, get_fmember, get_all_members, delete_fm
from src.core.models.school_institution import create_school, get_school, delete_school
from src.core.database import db
from src.core.models.employees import get_all_employees_by_institution_job, get_all_employees_by_profession, serialize_employee
from src.core.models.horses import get_all_horses
from src.core.models.work_log import get_worklog, delete_worklog_data, create_worklog_data
from src.core.models.documents import upload_document, delete_document, download_document, get_file_name, create_bd_document, delete_bd_document, get_bd_document
from src.core.models.jya.jya_documents import search_and_order_jya
from src.core.validations import allowed_file, validate_jya_data, validate_family_member_data, validate_school_institution_data
from src.core.models.documents.document_type import get_document_types_by_names
from src.core.models.documents.document_type.document_type import DocumentType
from io import BytesIO
import requests
from src.web.handlers.paginator import get_config_pager

jya_blueprint = Blueprint('jya', __name__)


@jya_blueprint.route('/jya')
@login_required
@permission_required('jya_index')
def jya():
    page = request.args.get('page', default=1, type=int)
    jya, total_pages = search_jya()

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    return render_template(
        'jya.html',
        jyas=jya,
        order_direction='asc',
        page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page)


@jya_blueprint.route('/jya', methods=['POST'])
@login_required
@permission_required('jya_new')
def create_jya_route():
    data = request.json
    try:
        validate_jya_data(data)
        jya = create_jya(**data)
        return jsonify(jya)
    except ValueError as e:
        return jsonify({'error': str(e)})


@jya_blueprint.route('/jya/<int:id>', methods=['GET'])
@login_required
@permission_required('jya_show')
def get_jya_route(id):
    try:
        jya = get_jya(id)
        return jsonify(jya)
    except ValueError as e:
        return jsonify({'error': str(e)})


@jya_blueprint.route('/jya/search', methods=['GET'])
@login_required
@permission_required('jya_index')
def search_jya_routes():
    name = request.args.get('name')
    lastname = request.args.get('lastname')
    dni = request.args.get('dni')
    page = request.args.get('page', default=1, type=int)
    order_by = request.args.get('order_by')
    order_direction = request.args.get('order_direction')
    jyas, total_pages = search_jya(name=name, lastname=lastname, dni=dni,
                                   order_by=order_by, order_direction=order_direction, page_number=page)

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    return render_template(
        'jya.html',
        jyas=jyas,
        order_direction=order_direction,
        page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page)


@jya_blueprint.route('/jya_Data/<int:jya_id>', methods=['GET'])
@login_required
@permission_required('jya_show')
def detail(jya_id):
    jya = get_jya(jya_id)
    if jya:
        return render_template(
            'jya_detail.html',
            jya=jya,
            miembros=get_all_members(jya_id),
            school=get_school(
                jya['id_school']),
            worklog=get_worklog(jya_id))
    else:
        flash('J&A no encontrado', 'danger')
        return redirect(url_for('jya.jya'))


@jya_blueprint.route('/jya/detalle/<int:id>', methods=['PUT'])
@login_required
@permission_required('jya_update')
def update_jya_route(id):
    data = request.json
    try:
        validate_jya_data(data)
        update_jya(id, **data)
        return jsonify({'success': True}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@jya_blueprint.route('/jya/<int:id>', methods=['DELETE'])
@login_required
@permission_required('jya_destroy')
def delete_jya_route(id):
    success = delete_jya(id)
    return jsonify({'success': success})


@jya_blueprint.route('/jya/family_get/<int:family_member_id>', methods=['GET'])
@login_required
@permission_required('jya_show')
def get_fm_route(family_member_id):
    try:
        fm = get_fmember(family_member_id)
        return fm
    except ValueError as e:
        return jsonify({'error': str(e)})


@jya_blueprint.route('/jya/<int:jya_id>/family', methods=['POST'])
@login_required
@permission_required('jya_new')
def create_family_member(jya_id):
    data = request.json
    try:
        validate_family_member_data(data)
        data['jya_id'] = jya_id
        create_fmember(**data)
        return jsonify({'success': True}), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@jya_blueprint.route('/jya/<int:jya_id>/family/<int:family_member_id>',
                     methods=['GET'])
@login_required
@permission_required('jya_show')
def get_family_member(jya_id, family_member_id):
    family_member = get_fmember(family_member_id)
    if family_member and family_member['jya_id'] == jya_id:
        return jsonify(family_member)
    else:
        return jsonify(
            {'error': 'Miembro de la familia no encontrado o no asociado con este J&A'}), 404


@jya_blueprint.route('/jya/<int:jya_id>/family/<int:family_member_id>',
                     methods=['DELETE'])
@login_required
@permission_required('jya_destroy')
def delete_family_member(family_member_id, jya_id):
    if delete_fm(family_member_id, jya_id):
        return jsonify(
            {'message': 'Miembro de la familia eliminado con éxito'})
    else:
        return jsonify(
            {'error': 'Miembro de la familia no encontrado o no asociado con este J&A'}), 404


@jya_blueprint.route('/jya/<int:jya_id>/schoolin', methods=['POST'])
@login_required
@permission_required('jya_new')
def create_school_institution(jya_id):
    data = request.json
    try:
        validate_school_institution_data(data)
        if (not has_school(jya_id)):
            school = create_school(**data)
            assign_school(jya_id, school)
            return jsonify({'success': True}), 200
        else:
            flash(message="Ya tiene una Institucion asignada", category='error')
            return jsonify({'error': 'Ya tiene una Institucion asignada'})

    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@jya_blueprint.route('/jya/<int:id>/institution-delete', methods=['DELETE'])
@login_required
@permission_required('jya_destroy')
def delete_institution_route(id):
    success = delete_school(id)
    return jsonify({'success': success})


@jya_blueprint.route('/jya/worklog-create', methods=['GET'])
@login_required
@permission_required('jya_show')
def get_worklog_data():
    horses = get_all_horses()
    terapist = get_all_employees_by_institution_job(['Terapeuta'])
    conductors = get_all_employees_by_institution_job(['Conductor'])
    assistants = get_all_employees_by_institution_job(['Auxiliar de pista'])
    professors = get_all_employees_by_profession(['Profesor'])

    prof_terap = professors + terapist

    try:
        return {
            'professors_and_therapists': [
                serialize_employee(p) for p in prof_terap], 'conductors': [
                serialize_employee(c) for c in conductors], 'assistants': [
                serialize_employee(a) for a in assistants], 'horses': horses}
    except Exception as e:
        print(f"Error al serializar empleados: {e}")
        return {}


@jya_blueprint.route('/jya/worklog-create/<int:id>', methods=['POST'])
@login_required
@permission_required('jya_new')
def create_worklog(id):
    data = request.json
    data['jya_id'] = id

    days_of_week = [False] * 7
    if 'days' in data:
        for day_index in data['days']:
            days_of_week[int(day_index)] = True
        del data['days']

    data['day'] = days_of_week
    create_worklog_data(**data)
    return jsonify({'success': "Se creó el WorkLog"})


@jya_blueprint.route('/jya/worklog-delete/<int:id>', methods=['DELETE'])
@login_required
@permission_required('jya_destroy')
def delete_worklog_route(id):
    success = delete_worklog_data(id)
    return jsonify({'success': success})


@jya_blueprint.route('/jya/<int:id>/documents', methods=['GET'])
@login_required
@permission_required('jya_index')
def view_jya_documents(id):
    '''Obtener todos los documentos relacionados al caballo pasado por parametro'''
    jya = get_jya(id)

    document_names = [
        "Entrevista",
        "Evaluación",
        "Planificaciones",
        "Evolución",
        "Crónicas",
        "Documental"
    ]

    document_types = get_document_types_by_names(document_names)

    document_type_dict = {
        doc_type.id: doc_type.name for doc_type in document_types}

    query_params = {
        'title': request.args.get('title', ''),
        'document_type': request.args.get('document_type', ''),
        'order_by': request.args.get('order_by', 'date'),
        'order_dir': request.args.get('order_dir', 'asc')
    }

    document_details = search_and_order_jya(query_params, id)

    return render_template(
        'jya-documentacion.html',
        jya=jya,
        document_types=document_types,
        document_details=document_details,
        document_type_dict=document_type_dict,
        order_dir=request.args.get(
            'order_dir',
            'asc'))


@jya_blueprint.route('/jya/documents/<int:document_id>/delete',
                     methods=['POST'])
@login_required
@permission_required('jya_destroy')
def delete_jya_document(document_id):
    '''Elimina el documento ingresado por parametro, primero del miniO, luego de la bd'''
    jya_id = request.form.get('jya_id')

    document = get_bd_document(id=document_id)

    if not document:
        flash('Documento no encontrado.', 'error')
        return redirect(url_for('jya.jya'))

    if not document.external_link:
        bucket_name = "grupo44"
        file_name = get_file_name(document.url)
        delete_document(bucket_name=bucket_name, file_name=file_name)

    delete_bd_document(id=document_id)

    flash('Documento eliminado exitosamente.', 'success')

    return redirect(url_for('jya.view_jya_documents', id=jya_id))


@jya_blueprint.route('/jya/<int:id>/documents', methods=['POST'])
@login_required
@permission_required('jya_new')
def upload_jya_document(id):
    '''Sube el archivo a miniO si es efectivamente uno, luego se guarda en la bd sin importar el tipo(enlace o archivo)'''
    jya = get_jya(id)

    if not jya:
        flash('JyA no encontrado.', 'error')
        return redirect(url_for('jya.jya'))

    document_type_id = request.form.get('document_type')
    file = request.files.get('file')
    external_link = request.form.get('external_link')
    title = request.form.get('title')

    tipo = DocumentType.query.get(document_type_id)

    is_external = False

    if not file and not external_link:
        flash('Debe proporcionar un archivo o un enlace externo.', 'error')
        return redirect(url_for('jya.view_jya_documents', id=id))

    if file and external_link:
        flash('Debe proporcionar un archivo o un enlace externo.', 'error')
        return redirect(url_for('jya.view_jya_documents', id=id))

    if file:
        filename = file.filename
        if filename == '':
            flash('No se ha seleccionado un archivo.', 'error')
            return redirect(url_for('jya.view_jya_documents', id=id))

        if allowed_file(file.filename):
            try:
                url = upload_document(
                    name=jya['name'], file=file, document_type=tipo)
            except Exception as e:
                flash(f'Error al subir el archivo: {str(e)}', 'error')
                return redirect(url_for('jya.view_jya_documents', id=id))
        else:
            flash(
                'Formato de archivo no permitido. Solo se permiten PDF, DOC, XLS, JPEG.',
                'error')
            return redirect(url_for('jya.view_jya_documents', id=id))
    else:
        url = external_link
        is_external = True

    try:
        create_bd_document(
            file_url=url,
            document_type_id=document_type_id,
            jya=jya,
            is_external=is_external,
            title=title)
        flash('Documento subido con éxito.', 'success')
    except Exception as e:
        flash(
            f'Error al guardar el documento en la base de datos: {
                str(e)}', 'error')

    return redirect(url_for('jya.view_jya_documents', id=id))


@jya_blueprint.route('/jya/documents/<int:document_id>/download',
                     methods=['GET'])
@login_required
@permission_required('jya_show')
def download_jya_document(document_id):
    '''Obtiene el documento en caso de ser un archivo y lo retorna, redirecciona a la url en caso de ser externo'''
    document = get_bd_document(id=document_id)
    if not document:
        flash('Documento no encontrado.', 'error')
        return redirect(url_for('jya.jya'))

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
