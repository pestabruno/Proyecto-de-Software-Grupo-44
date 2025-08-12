from flask import Blueprint, json, render_template, request, redirect, url_for, flash, jsonify

from src.core.models.roles import get_roles
from src.core.models.users import create_user, delete_user, flip_status_user, get_filtered_and_sorted_users, get_fullinfo_user, get_user_by_id_or_email, update_user
from src.web.permissions import login_required, permission_required
from src.web.handlers.paginator import get_config_pager


user_admin_blueprint = Blueprint('user_admin', __name__)


@user_admin_blueprint.route('/usuarios-admin', methods=['GET', 'POST'])
@login_required
@permission_required('user_index')
def usuarios():
    filterValue = request.args.get('query', default=None, type=str)
    page = request.args.get('page', default=1, type=int)
    sort = request.args.get('sort', default=None, type=str)
    order = request.args.get('order', default='asc', type=str)
    rol = request.args.get('rol', default=None, type=int)
    users, total_pages = get_filtered_and_sorted_users(
        page=page, query=filterValue, sort=sort, order=order, role_id=rol)

    lista = [get_fullinfo_user(user) for user in users]
    roles = get_roles()

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    if request.method == 'GET':
        return render_template(
            'usuarios.html',
            users=lista,
            current_page=page,
            total_pages=total_pages,
            start_page=start_page,
            end_page=end_page,
            query=filterValue,
            sort=sort,
            order=order,
            roles=roles,
            role_id=rol
        )
    elif request.method == 'POST':
        action = request.form.get('action')
        if (action is None):
            action = json.loads(request.data).get('action')
        try:
            if action == 'create_user':
                email = request.form.get('email')
                alias = request.form.get('alias')
                password = request.form.get('password')
                password2 = request.form.get('password2')
                active = request.form.get('activo')
                role_id = request.form.get('role_id')

                active = True if active == '1' else False

                if password != password2:
                    return jsonify(
                        {'success': False, 'error': 'Las contraseñas no coinciden'}), 400

                error = create_user(
                    alias=alias,
                    email=email,
                    password=password,
                    role_id=role_id,
                    active=active)
                if not error:
                    flash(message="Usuario registrado exitosamente!", category='success')
                    return redirect(url_for('user_admin.usuarios', page=page))
                else:
                    flash(message=error, category='error')
                    return redirect(url_for('user_admin.usuarios', page=page))

            elif action == 'delete_user':
                user_id = json.loads(request.data).get('id')
                success = delete_user(user_id)
                if success:
                    page = request.args.get('page', default=1, type=int)
                    users, total_pages = get_filtered_and_sorted_users(
                        page=page, query=filterValue, sort=sort, order=order)
                    lista = [get_fullinfo_user(user) for user in users]
                    table_html = render_template(
                        '/ajax-templates/users-table.html',
                        users=lista,
                        current_page=page,
                        total_pages=total_pages,
                        start_page=max(1, page - 5),
                        end_page=min(total_pages, page + 4),
                        role_id=rol
                    )
                    return jsonify(
                        {'success': True, 'table_html': table_html}), 200
                return jsonify(
                    {'success': False, 'error': 'Empleado no encontrado.'}), 404

            elif action == 'flip_user_status':
                user_id = request.form.get('id')
                if flip_status_user(user_id):
                    return jsonify({'success': True}), 200
                else:
                    return jsonify(
                        {'success': False, 'error': 'Empleado no encontrado.'}), 404

        except Exception as e:
            return jsonify(
                {'success': False, 'error': 'Error al procesar tu petición: {}'.format(str(e))}), 500

    # Return genérico si no se cumple ninguna condición
    return jsonify(
        {'success': False, 'error': 'Método no soportado o acción no válida.'}), 400


@user_admin_blueprint.route('/usuarios-admin/page', methods=['GET'])
@login_required
@permission_required('user_index')
def get_users():
    filterValue = request.args.get('query', default=None, type=str)
    page = request.args.get('page', default=1, type=int)
    sort = request.args.get('sort', default=None, type=str)
    order = request.args.get('order', default='asc', type=str)
    rol = request.args.get('role', default=None, type=int)
    users, total_pages = get_filtered_and_sorted_users(
        page=page, query=filterValue, sort=sort, order=order, role_id=rol)

    lista = [get_fullinfo_user(user) for user in users]
    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    table_html = render_template(
        '/ajax-templates/users-table.html',
        users=lista,
        current_page=page,
        total_pages=total_pages,
        start_page=start_page,
        end_page=end_page,
        sort=sort,
        order=order,
        role_id=rol,
        max_visible_pages=max_visible_pages)

    return jsonify({'table_html': table_html, 'current_page': page,
                   'total_pages': total_pages, 'sort': sort, 'order': order, 'role_id': rol}), 200


@user_admin_blueprint.route('/usuarios-admin/obtener-detalle', methods=['GET'])
@login_required
@permission_required('user_show')
def get_user():
    user_id = request.args.get('id')
    if not user_id:
        return jsonify({'error': 'ID de usuario no proporcionado'}), 400

    user = get_user_by_id_or_email(id=int(user_id))
    if not user:
        return jsonify({'error': 'Usuario no encontrado'}), 404

    user_info = get_fullinfo_user(user)
    return jsonify(user_info)


@user_admin_blueprint.route('/usuarios-admin/actualizar', methods=['POST'])
@login_required
@permission_required('user_update')
def update_user_route():
    user_id = request.form.get('id')
    alias = request.form.get('alias')
    email = request.form.get('email')
    role_id = request.form.get('role_id')

    error = update_user(id=user_id, alias=alias, email=email, role_id=role_id)
    if (not error):
        return jsonify({'success': True}), 200
    else:
        return jsonify({'error': error}), 400
