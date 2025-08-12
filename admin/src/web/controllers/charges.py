from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from src.core.models.payments import get_payment_types_filtered_by_names
from src.web.permissions import login_required, permission_required
from src.core.models.charges import create_charge, get_charge, search_charges, update_charge, delete_charge
from src.core.models.jya import get_all_jya
from src.core.models.employees import get_all_employee
from src.core.validations import between_validate_dates, validate_charge_data
from src.web.handlers.paginator import get_config_pager

charges_blueprint = Blueprint('charges', __name__)


@charges_blueprint.route('/cobros')
@login_required
@permission_required('charges_index')
def cobros():
    '''Obtiene todos los cobros, los pagina y luego los retorna'''

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    payment_method = request.args.get('payment_method')
    employee_name_lastname = request.args.get('employee_name_lastname')
    jya_name = request.args.get('jya_name')
    order_by = request.args.get('order_by', 'payment_date')
    order_direction = request.args.get('order_direction', 'asc')
    page = request.args.get('page', default=1, type=int)

    if start_date or end_date:
        errors = between_validate_dates(start_date, end_date)
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('charges.cobros'))

    charges, total_pages = search_charges(
        employee_name_lastname, jya_name, payment_method, start_date, end_date, order_by, order_direction, page)

    max_visible_pages, start_page, end_page = get_config_pager(
        page, total_pages)

    payment_names = [
        "Efectivo",
        "Tarjeta de Crédito",
        "Tarjeta de Débito",
        "Transferencia"
    ]

    payment_types = get_payment_types_filtered_by_names(payment_names)
    employees = get_all_employee()
    jyas = get_all_jya()

    return render_template(
        'charges.html',
        charges=charges,
        order_by=order_by,
        order_direction=order_direction,
        page=page,
        total_pages=total_pages,
        max_visible_pages=max_visible_pages,
        start_page=start_page,
        end_page=end_page,
        payment_types=payment_types,
        employees=employees,
        jyas=jyas)


@charges_blueprint.route('/cobros/nuevo', methods=['POST'])
@login_required
@permission_required('charges_new')
def nuevo_cobro():
    """Crea un nuevo cobro"""
    data = request.json
    try:
        validate_charge_data(data)
        create_charge(**data)
        flash("Cobro registrado con éxito.", "success")
    except ValueError as e:
        flash(str(e), "error")

    return jsonify('success')


@charges_blueprint.route('/cobros/<int:id>', methods=['GET'])
@login_required
@permission_required('charges_show')
def ver_cobro(id):
    '''Obtiene de la bd el cobro con id pasado por parametro'''
    try:
        charge = get_charge(id)
        return jsonify(charge)
    except ValueError as e:
        flash("Hubo un error al obtener el cobro.", "error")
        return redirect(url_for('charges.cobros'))


@charges_blueprint.route('/cobros/<int:id>/editar', methods=['PUT'])
@login_required
@permission_required('charges_update')
def editar_cobro(id):
    """Edita el cobro a partir de los datos recibidos del formulario"""
    data = request.json
    try:
        validate_charge_data(data)
        update_charge(id, **data)
        flash("Cobro actualizado con éxito.", "success")
    except ValueError as e:
        flash(str(e), "error")

    return jsonify('success')


@charges_blueprint.route('/cobros/<int:id>/eliminar', methods=['DELETE'])
@login_required
@permission_required('charges_destroy')
def eliminar_cobro(id):
    '''Borra de la bd el cobro recibido por parametro'''
    try:
        delete_charge(id)
        flash("Cobro eliminado con éxito.", "success")
    except ValueError as e:
        flash("Hubo un error al eliminar el cobro.", "error")

    return jsonify('success')
