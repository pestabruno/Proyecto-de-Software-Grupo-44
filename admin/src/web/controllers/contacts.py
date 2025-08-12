from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from src.core.models.contacts import paginate_contacts, get_contact, delete_contact, create_contact, update_contact
from src.web.handlers.paginator import get_config_pager
from src.web.permissions import login_required, permission_required

contacts_blueprint = Blueprint('contacts', __name__)


@contacts_blueprint.route('/contactos')
@login_required
@permission_required('contacts_index')
def contactos():
    """Obtiene todos los contactos, los pagina y luego los retorna"""

    page = request.args.get('page', type=int)
    sort = request.args.get('sort', type=str)
    order = request.args.get('order', type=str)
    status = request.args.get('status', type=str)
    if status == '':
        status = None

    contacts, total_pages = paginate_contacts(page_number=1)
    if (page):
        contacts, total_pages = paginate_contacts(
            status=status, sort=sort, order=order, page_number=page)
    else:
        page = 1

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    if request.args.get('action') == 'load_page':
        table_html = render_template(
            '/ajax-templates/contacts-table.html',
            contacts=contacts,
            current_page=page,
            total_pages=total_pages,
            max_visible_pages=max_visible_pages,
            start_page=start_page,
            end_page=end_page)
        return jsonify({'success': True, 'table_html': table_html}), 200

    return render_template(
        'contacts.html',
        contacts=contacts,
        current_page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page)


@contacts_blueprint.route('/contactos/eliminar_contacto', methods=['POST'])
@login_required
@permission_required('contacts_destroy')
def eliminar_contacto():
    """Elimina un contacto"""
    data = request.json

    contact = get_contact(data['id'])

    if contact:
        delete_contact(data['id'])
        page = data['page']
        contacts, total_pages = paginate_contacts(page_number=page)

        max_visible_pages, start_page, end_page = get_config_pager(
            page, total_pages)
        table_html = render_template(
            '/ajax-templates/contacts-table.html',
            contacts=contacts,
            current_page=page,
            total_pages=total_pages,
            max_visible_pages=max_visible_pages,
            start_page=start_page,
            end_page=end_page)
        return jsonify({'success': True, 'table_html': table_html}), 200
    else:
        return jsonify(
            {'success': False, 'message': 'Contacto no encontrado'}), 404


@contacts_blueprint.route('/contactos/detalles-contacto',
                          methods=['GET', 'POST'])
@login_required
@permission_required('contacts_show')
def detalles_contacto():
    """Obtiene los detalles de un contacto"""
    id = request.args.get('id', type=int)
    contact = get_contact(id)
    if contact:
        return render_template('contact_detail.html', contact=contact)
    else:
        flash('Contacto no encontrado', 'danger')
        return redirect(url_for('contacts.contactos'), id=id)


@contacts_blueprint.route('/contactos/editar-contacto', methods=['POST'])
@login_required
@permission_required('contacts_update')
def editar_contacto():
    """Edita un contacto"""
    data = request.json

    contact = get_contact(data['id'])

    if contact:

        data.pop('id', None)

        update_contact(contact.id, **data)

        return jsonify({'success': True}), 200
    else:
        return jsonify(
            {'success': False, 'message': 'Contacto no encontrado'}), 404
