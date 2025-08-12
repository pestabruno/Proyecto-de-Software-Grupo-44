from flask import Blueprint, jsonify, render_template, request, redirect, url_for, flash, session
from src.core.models.employees import get_all_employee, get_shortinfo_employee
from src.web.permissions import login_required, permission_required
from src.core.models.payments import delete_payment, get_filtered_and_sorted_payments, get_fullinfo_payment, get_payment_by_id, get_payment_type_by_name, get_payment_type_name_by_id, get_payment_types, get_payment_types_filtered_by_names, register_payment, update_payment
from src.web.handlers.paginator import get_config_pager
payments_blueprint = Blueprint('payments', __name__)


@payments_blueprint.route('/pagos', methods=['GET', 'POST'])
@login_required
@permission_required('payment_index')
@permission_required('payment_new')
@permission_required('payment_update')
@permission_required('payment_destroy')
@permission_required('payment_show')
def pagos():
    page = request.args.get('page', default=1, type=int)
    sort = request.args.get('sort', default=None, type=str)
    order = request.args.get('order', default='asc', type=str)
    type_id = request.args.get('type_id', default=None, type=int)
    date_from = request.args.get('date_from', default=None, type=str)
    date_to = request.args.get('date_to', default=None, type=str)
    lista, total_pages, start_page, end_page, payment_types, lista_empleados, max_visible_pages = get_data_pagos(
        page=page, sort=sort, order=order, type_id=type_id, date_from=date_from, date_to=date_to)

    if request.method == 'GET':
        return render_template(
            'pagos.html',
            pagos=lista,
            current_page=page,
            total_pages=total_pages,
            start_page=start_page,
            end_page=end_page,
            sort=sort,
            order=order,
            tipos=payment_types,
            empleados=lista_empleados,
            type_id=type_id,
            max_visible_pages=max_visible_pages)
    elif request.method == 'POST':
        action = request.form.get('action')

        try:
            if action == 'create_payment':
                description = request.form.get('description')
                amount = request.form.get('amount')
                date = request.form.get('date')
                payment_type_id = request.form.get('payment_type')
                if payment_type_id == '' or payment_type_id is None:
                    flash(
                        message='Debe seleccionar un tipo de pago',
                        category='error')
                beneficiary_id = request.form.get(
                    'beneficiary_id', default=None)
                if beneficiary_id == '':
                    beneficiary_id = None
                    if get_payment_type_name_by_id(
                            payment_type_id) == 'Honorarios':
                        flash(
                            message='Debe seleccionar un empleado',
                            category='error')

                register_payment(
                    description=description,
                    amount=amount,
                    date=date,
                    payment_type_id=payment_type_id,
                    beneficiary_id=beneficiary_id)

                success = 'Usuario registrado exitosamente!'
                flash(message=success, category='success')
                return redirect(url_for('payments.pagos', page=page))
            elif action == 'delete_payment':
                payment_id = request.form.get('id')
                sort = request.form.get('sort', default=None)
                order = request.form.get('order', default='asc')
                success = delete_payment(payment_id)
                if success:
                    page = request.args.get('page', default=1, type=int)
                    payments, total_pages = get_filtered_and_sorted_payments(
                        page=page, sort=sort, order=order)
                    lista = [get_fullinfo_payment(p) for p in payments]
                    table_html = render_template(
                        '/ajax-templates/payments-table.html',
                        pagos=lista,
                        current_page=page,
                        total_pages=total_pages,
                        start_page=max(
                            1,
                            page - 5),
                        end_page=min(
                            total_pages,
                            page + 4),
                        type_id=type_id)
                    return jsonify(
                        {'success': True, 'table_html': table_html, }), 200
                return jsonify(
                    {'success': False, 'error': 'Empleado no encontrado.'}), 404

        except Exception as e:

            flash(message='Error al procesar tu petición', category='error')
            return redirect(
                url_for(
                    'payments.pagos',
                    page=page))  # Redirect to GET


@payments_blueprint.route('/pagos/actualizar', methods=['POST'])
@login_required
@permission_required('payment_update')
def pagos_actualizar():
    pago_id = request.form.get('id')
    description = request.form.get('description', default=None)
    amount = request.form.get('amount', default=None)
    date = request.form.get('date', default=None)
    pago_type_id = request.form.get('pago_type_id', default=None)
    beneficiary_id = request.form.get('beneficiary_id', default=None)
    if beneficiary_id == '':
        beneficiary_id = None
    error = update_payment(
        payment_id=pago_id,
        description=description,
        date=date,
        amount=amount,
        payment_type_id=pago_type_id,
        beneficiary_id=beneficiary_id)

    if (not error):
        return jsonify({'success': True}), 200
    else:
        return jsonify({'error': error}), 400


@payments_blueprint.route('/pagos/get_payment', methods=['GET'])
@login_required
def get_payment():
    payment_id = request.args.get('id', default=None, type=int)
    name = request.args.get('name', default=None, type=str)
    if name:
        try:
            payment = get_payment_type_by_name(name)
            if payment:
                response_data = {
                    'id': payment.id,
                }
                return jsonify(response_data), 200
            else:
                return jsonify({'error': 'Pago no encontrado'}), 404
        except Exception as e:
            return jsonify({'error': 'Error interno del servidor'}), 500
    if not payment_id:
        return jsonify({'error': 'ID del pago no proporcionado'}), 400

    try:
        payment = get_payment_by_id(payment_id)
        if payment:
            response_data = get_fullinfo_payment(payment)

            return jsonify(response_data), 200
        else:
            return jsonify({'error': 'Pago no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': 'Error interno del servidor'}), 500


@payments_blueprint.route('/pagos/get_ordered_sorted_payments',
                          methods=['GET'])
@login_required
def pagos_ordenados():
    page = request.args.get('page', default=1, type=int)
    sort = request.args.get('sort', default=None, type=str)
    order = request.args.get('order', default='asc', type=str)
    type_id = request.args.get('type_id', default=None, type=int)
    date_from = request.args.get('date_from', default=None, type=str)
    date_to = request.args.get('date_to', default=None, type=str)
    lista, total_pages, start_page, end_page, payment_types, lista_empleados, max_visible_pages = get_data_pagos(
        page=page, sort=sort, order=order, type_id=type_id, date_from=date_from, date_to=date_to)
    table_html = render_template(
        '/ajax-templates/payments-table.html',
        pagos=lista,
        current_page=page,
        total_pages=total_pages,
        start_page=start_page,
        end_page=end_page,
        sort=sort,
        order=order,
        tipos=payment_types,
        empleados=lista_empleados,
        type_id=type_id,
        max_visible_pages=max_visible_pages)
    return jsonify({'table_html': table_html, 'total_pages': total_pages,
                   'page': page, 'type_id': type_id}), 200


def get_data_pagos(
        page=1,
        sort=None,
        order='asc',
        type_id=None,
        date_from=None,
        date_to=None):
    payments, total_pages = get_filtered_and_sorted_payments(
        page=page, sort=sort, order=order, payment_type_id=type_id, start_date=date_from, end_date=date_to)

    lista = [get_fullinfo_payment(p) for p in payments]
    payment_names = [
        "Honorarios",
        "Proveedor",
        "Gastos Varios",
    ]

    payment_types = get_payment_types_filtered_by_names(payment_names)

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    empleados = get_all_employee()
    lista_empleados = [get_shortinfo_employee(e) for e in empleados]

    return lista, total_pages, start_page, end_page, payment_types, lista_empleados, max_visible_pages
