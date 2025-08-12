from io import BytesIO
from flask import Blueprint, jsonify, render_template, request, redirect, send_file, url_for, flash, session
from src.core.validations import allowed_file
from src.core.models.documents.document_type import get_documenttype_by_name
from src.core.models import employees
from src.core.models.employees import assign_institution_job, assign_profession, create_employee, delete_employee, get_employee, get_filtered_and_sorted_employees, get_fullinfo_employee, get_shortinfo_employee, unassign_institution_job, unassign_profession, update_employee
from src.core.models.employees.emergency_contact import create_emergency_contact, delete_emergency_contact, update_emergency_contact
from src.core.models.institution_jobs import add_job, delete_job, get_all_institutional_jobs, update_job
from src.core.models.professions import add_profession, delete_profession, get_all_professions, update_profession
from src.web.permissions import login_required, permission_required
from src.core.models.documents import update_bd_document, upload_document, delete_document, download_document, get_file_name, create_bd_document, delete_bd_document, get_bd_document
import requests

from src.web.handlers.paginator import get_config_pager

team_blueprint = Blueprint('team', __name__)


@team_blueprint.route('/equipo', methods=['GET', 'POST'])
@login_required
@permission_required('team_index')
def equipo():
    filterValue = request.args.get('query', default=None, type=str)
    page = request.args.get('page', default=1, type=int)
    sort = request.args.get('sort', default=None, type=str)
    order = request.args.get('order', default='asc', type=str)
    job = request.args.get('job', default=None, type=int)
    empleados, total_pages = get_filtered_and_sorted_employees(
        page=page, query=filterValue, sort=sort, order=order, job_id=job)

    lista = [get_shortinfo_employee(emp) for emp in empleados]
    professions = get_all_professions()
    institutional_jobs = get_all_institutional_jobs()
    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)
    if request.method == 'GET':
        return render_template(
            'equipo.html',
            empleados=lista,
            current_page=page,
            total_pages=total_pages,
            start_page=start_page,
            end_page=end_page,
            query=filterValue,
            sort=sort,
            order=order,
            profesiones=professions,
            trabajos=institutional_jobs,
            job=job,
            max_visible_pages=max_visible_pages)

    elif request.method == 'POST':
        action = request.form.get('action')

        try:
            if action == 'create_employee':
                name = request.form.get('name')
                lastname = request.form.get('lastname')
                dni = request.form.get('dni')
                address = request.form.get('address')
                locality = request.form.get('locality')
                phone = request.form.get('phone')
                email = request.form.get('email')
                start_date = request.form.get('start_date')
                end_date = request.form.get('end_date')
                insurance = request.form.get('insurance')
                affiliate_number = request.form.get('affiliate_number')
                condition = request.form.get('condition')
                active = True

                employee_data = {
                    'name': name,
                    'lastname': lastname,
                    'dni': dni,
                    'address': address,
                    'locality': locality,
                    'phone': phone,
                    'email': email,
                    'start_date': start_date,
                    'end_date': end_date,
                    'insurance': insurance,
                    'affiliate_number': affiliate_number,
                    'condition': condition,
                    'active': active
                }

                existing_employee, errorStatus = create_employee(
                    **employee_data)
                if existing_employee:
                    success = 'Empleado registrado exitosamente'
                    flash(message=success, category='success')
                else:
                    flash(message=errorStatus, category='error')

            elif action == 'delete_employee':
                employee_id = request.form.get('id')
                success = delete_employee(employee_id)
                if success:
                    page = request.args.get('page', default=1, type=int)
                    empleados, total_pages = get_filtered_and_sorted_employees(
                        page=page, query=filterValue, sort=sort, order=order)
                    lista = [employees.get_shortinfo_employee(
                        emp) for emp in empleados]
                    table_html = render_template(
                        '/ajax-templates/employees-table.html',
                        empleados=lista,
                        current_page=page,
                        total_pages=total_pages,
                        start_page=max(
                            1,
                            page - 5),
                        end_page=min(
                            total_pages,
                            page + 4),
                        job=job,
                        query=filterValue)
                    return jsonify(
                        {'success': True, 'table_html': table_html}), 200
                return jsonify(
                    {'success': False, 'error': 'Empleado no encontrado.'}), 404
            elif action == 'flip_employee_status':
                employee_id = request.form.get('id')
                if employees.flip_status_employee(employee_id):
                    return jsonify({'success': True}), 200
                else:
                    return jsonify({'error': 'Empleado no encontrado.'}), 404

            return redirect(url_for('team.equipo', page=page))

        except Exception as e:
            flash(message='Error al procesar tu petición', category='error')
            return redirect(url_for('team.equipo', page=page))


@team_blueprint.route('/equipo/page', methods=['GET'])
@login_required
@permission_required('team_index')
def get_employees():
    filterValue = request.args.get('query', default=None, type=str)
    page = request.args.get('page', default=1, type=int)
    sort = request.args.get('sort', default=None, type=str)
    order = request.args.get('order', default='asc', type=str)
    job_id = request.args.get('job', default=None, type=int)
    empleados, total_pages = get_filtered_and_sorted_employees(
        page=page, query=filterValue, sort=sort, order=order, job_id=job_id)

    lista = [employees.get_shortinfo_employee(emp) for emp in empleados]

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    table_html = render_template(
        '/ajax-templates/employees-table.html',
        empleados=lista,
        current_page=page,
        total_pages=total_pages,
        start_page=start_page,
        end_page=end_page,
        sort=sort,
        order=order,
        job=job_id,
        query=filterValue,
        max_visible_pages=max_visible_pages)

    return jsonify({'table_html': table_html, 'current_page': page,
                   'total_pages': total_pages, 'sort': sort, 'order': order, 'job': job_id}), 200


@team_blueprint.route('/equipo/detalles-empleado', methods=['GET', 'POST'])
@login_required
@permission_required('team_show')
def detalle_empleado():
    if request.method == 'GET':
        employee_id = request.args.get('id')
        employee = get_fullinfo_employee(id=employee_id)
        professions = get_all_professions()
        institutional_jobs = get_all_institutional_jobs()

        if not employee:
            return jsonify({'error': 'Empleado no encontrado.'}), 404

        return render_template(
            'detalles-empleado.html',
            employee=employee,
            professions=professions,
            institutional_jobs=institutional_jobs)

    elif request.method == 'POST':
        employee_id = request.form.get('id')
        action = request.form.get('action')

        if action == 'update_general_info':
            name = request.form.get('name')
            lastname = request.form.get('lastname')
            dni = request.form.get('dni')
            address = request.form.get('address')
            locality = request.form.get('locality')
            phone = request.form.get('phone')
            email = request.form.get('email')
            start_date = request.form.get('start_date')
            end_date = request.form.get('end_date')
            insurance = request.form.get('insurance')
            affiliate_number = request.form.get('affiliate_number')
            condition = request.form.get('condition')
            active = True

            employee_data = {
                'name': name,
                'lastname': lastname,
                'dni': dni,
                'address': address,
                'locality': locality,
                'phone': phone,
                'email': email,
                'start_date': start_date,
                'end_date': end_date,
                'insurance': insurance,
                'affiliate_number': affiliate_number,
                'condition': condition,
                'active': active
            }

            error = update_employee(employee_id, **employee_data)

            if not error:
                flash(
                    message="Empleado actualizado correctamente",
                    category='success')
            else:
                flash(message=error, category='error')
            return redirect(url_for('team.detalle_empleado', id=employee_id))
        return jsonify({'error': 'Empleado no encontrado.'}), 404


@team_blueprint.route('/equipo/agregar-profesion', methods=['POST'])
@login_required
@permission_required('team_update')
def agregar_profesion():
    data = request.get_json()
    employee_id = data.get('employee_id')
    profession_id = data.get('profession_id')

    if assign_profession(employee_id, profession_id):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'No se pudo agregar la profesión'}), 400


@team_blueprint.route('/equipo/quitar-profesion', methods=['POST'])
@login_required
@permission_required('team_update')
def quitar_profesion():
    data = request.get_json()
    employee_id = data.get('employee_id')
    profession_id = data.get('profession_id')

    if unassign_profession(employee_id, profession_id):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'No se pudo quitar la profesión'}), 400


@team_blueprint.route('/equipo/agregar-job', methods=['POST'])
@login_required
@permission_required('team_update')
def agregar_job():
    data = request.get_json()
    employee_id = data.get('employee_id')
    job_id = data.get('job_id')

    if assign_institution_job(employee_id, job_id):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'No se pudo agregar el trabajo'}), 400


@team_blueprint.route('/equipo/quitar-job', methods=['POST'])
@login_required
@permission_required('team_update')
def quitar_job():
    data = request.get_json()
    employee_id = data.get('employee_id')
    job_id = data.get('job_id')

    if unassign_institution_job(employee_id, job_id):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'No se pudo quitar el trabajo'}), 400


@team_blueprint.route('/equipo/quitar-contacto-emergencia', methods=['POST'])
@login_required
@permission_required('team_update')
def quitar_contacto_emergencia():
    data = request.get_json()
    employee_id = data.get('employee_id')
    contact_id = data.get('contactos_emergencia_id')
    if delete_emergency_contact(contact_id):
        return jsonify({'success': True})
    else:
        return jsonify(
            {'error': 'No se pudo quitar el contacto de emergencia'}), 400


@team_blueprint.route('/equipo/editar-contacto-emergencia', methods=['POST'])
@login_required
@permission_required('team_update')
def editar_contacto_emergencia():
    data = request.get_json()
    contact_id = data.get('contactos_emergencia_id')
    name = data.get('name')
    phone = data.get('phone')
    relationship = data.get('relationship')
    if not name or not phone:
        return jsonify(
            {'error': 'telefono y nombre del contacto de emergencia son obligatorios'}), 400
    if update_emergency_contact(
            id=contact_id,
            name=name,
            phone=phone,
            relationship=relationship):
        return jsonify({'success': True})
    else:
        return jsonify(
            {'error': 'No se pudo editar el contacto de emergencia'}), 400


@team_blueprint.route('/equipo/agregar-contacto-emergencia', methods=['POST'])
@login_required
@permission_required('team_update')
def agregar_contacto_emergencia():
    data = request.get_json()
    employee_id = data.get('employee_id')
    name = data.get('name')
    phone = data.get('phone')
    relationship = data.get('relationship')
    if not name or not phone:
        return jsonify(
            {'error': 'telefono y nombre del contacto de emergencia son obligatorios'}), 400
    contact, error = create_emergency_contact(
        employee_id, name, phone, relationship)

    if contact:
        return jsonify({'success': True, 'contact': contact.as_dict()})
    else:
        return jsonify({'error': error}), 400


@team_blueprint.route('/equipo/delete-profession-or-job', methods=['POST'])
@login_required
@permission_required('team_update')
def eliminar_profesion_o_trabajo():
    data = request.get_json()
    id = data.get('id')
    is_job = data.get('is_job')
    if is_job:
        if delete_job(id):
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'No se pudo eliminar el trabajo'}), 400
    else:
        if delete_profession(id):
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'No se pudo eliminar la profesión'}), 400


@team_blueprint.route('/equipo/add-profession-or-job', methods=['POST'])
@login_required
@permission_required('team_update')
def agregar_profesion_o_trabajo():
    data = request.get_json()
    name = data.get('name')
    is_job = data.get('is_job')
    if is_job:
        id = add_job(name)
        if id:
            return jsonify({'success': True, 'id': id})
        else:
            return jsonify({'error': 'No se pudo eliminar el trabajo'}), 400
    else:
        id = add_profession(name)
        if id:
            return jsonify({'success': True, 'id': id})
        else:
            return jsonify({'error': 'No se pudo eliminar la profesión'}), 400


@team_blueprint.route('/equipo/update-profession-or-job', methods=['POST'])
@login_required
@permission_required('team_update')
def actualizar_profesion_o_trabajo():
    data = request.get_json()
    id = data.get('id')
    name = data.get('name')
    is_job = data.get('is_job')
    if is_job:
        if update_job(id, name):
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'No se pudo actualizar el trabajo'}), 400
    else:
        if update_profession(id, name):
            return jsonify({'success': True})
        else:
            return jsonify(
                {'error': 'No se pudo actualizar la profesión'}), 400


@login_required
@permission_required('team_show')
@team_blueprint.route('/equipo/mostrar-archivos', methods=['GET'])
def files_employee():
    employee_id = request.args.get('employee_id')
    employee = get_employee(id=employee_id)
    if not employee:
        flash('Empleado no encontrado', 'error')
        return redirect(url_for('team.equipo'))
    employee = get_fullinfo_employee(employee)
    return render_template('employee-files.html', employee=employee)


@team_blueprint.route('/equipo/descargar-documento', methods=['GET'])
@login_required
@permission_required('team_show')
def descargar_documento():
    document_id = request.args.get('document_id')
    document = get_bd_document(document_id)
    if not document:
        flash('Documento no encontrado.', 'error')
        return jsonify({'error': 'Documento no encontrado'}), 404

    bucket_name = "grupo44"
    file_name = get_file_name(document.url)
    file = download_document(bucket_name=bucket_name, file_name=file_name)

    response = requests.get(file)

    if response.status_code != 200:
        return redirect(file)
    file_data = BytesIO(response.content)
    return send_file(file_data, as_attachment=True,
                     download_name=file_name,
                     mimetype='application/octet-stream')


@team_blueprint.route('/equipo/cargar-documento', methods=['POST'])
@login_required
@permission_required('team_update')
def cargar_documento():
    """cargo un documento a un empleado"""
    employee_id = request.form.get('employee_id')
    document_id = request.form.get('file_id')

    employee = get_employee(id=employee_id)
    if not employee:
        return jsonify({'success': False,
                        'message': 'Empleado no encontrado.'})

    document_type_name = request.form.get('document_type')
    file = request.files.get('file')
    external_link = request.form.get('external_link')
    title = request.form.get('title')
    action = request.form.get('action')

    is_external = False

    if not file and not external_link:
        if (action == 'update'):
            update_bd_document(document_id, title=title)
            return jsonify({'success': True,
                            'message': 'Documento actualizado exitosamente.'})
        return jsonify(
            {'success': False, 'message': 'Debe proporcionar un archivo o un enlace externo.'})
    if file and external_link:
        return jsonify(
            {'success': False, 'message': 'Debe proporcionar un archivo o un enlace externo, no ambos.'})

    if file:
        filename = file.filename
        if filename == '':
            return jsonify({'success': False,
                            'message': 'No se ha seleccionado un archivo.'})
        if not allowed_file(filename):
            flash('Formato de archivo no permitido', 'error')
            return jsonify({'success': False,
                            'message': 'Formato de archivo no permitido.'})
        if not document_id:
            file_url = upload_document(
                f"{employee.name} {employee.lastname}", file, get_documenttype_by_name(document_type_name))
        else:
            document = get_bd_document(document_id)
            if not document:
                return jsonify({'success': False,
                                'message': 'Documento no encontrado.'})
            bucket_name = "grupo44"
            file_name = get_file_name(document.url)
            delete_document(bucket_name=bucket_name, file_name=file_name)
            file_url = upload_document(
                f"{employee.name} {employee.lastname}", file, get_documenttype_by_name(document_type_name))
    else:
        file_url = external_link
        is_external = True

    document_type_id = get_documenttype_by_name(document_type_name).id
    if not document_id:
        new_document = create_bd_document(
            file_url,
            document_type_id=document_type_id,
            employee=employee,
            is_external=is_external,
            title=title)
        return jsonify({'success': True,
                        'message': 'Documento cargado exitosamente.'})
    else:
        update_bd_document(
            document_id,
            title=title,
            document_type_id=document_type_id,
            url=file_url,
            external_link=is_external)
        return jsonify({'success': True,
                        'message': 'Documento actualizado exitosamente.'})


@team_blueprint.route('/equipo/eliminar-documento', methods=['POST'])
@login_required
@permission_required('team_update')
def eliminar_documento():
    data = request.json
    document_id = data.get('document_id')
    employee_id = data.get('employee_id')

    document = get_bd_document(document_id)

    if not document:
        return jsonify(
            {'success': False, 'message': 'Documento no encontrado.'}), 404

    try:
        if not document.external_link:
            bucket_name = "grupo44"
            file_name = get_file_name(document.url)
            delete_document(bucket_name=bucket_name, file_name=file_name)

        delete_bd_document(document_id)
        return jsonify({'success': True,
                        'message': 'Documento eliminado exitosamente.'})

    except Exception as e:
        return jsonify(
            {'success': False, 'message': 'Hubo un problema al eliminar el documento.'}), 500
