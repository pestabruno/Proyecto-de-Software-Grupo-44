from datetime import datetime
import re


def is_valid_name(name):
    """valida que el nombre sea un string sin numeros ni caracteres especiales"""
    return re.match(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s'-]+$", name)


def is_valid_dni(dni):
    """valida que el dni sea un número entero"""
    return re.match(r'^\d+$', dni) is not None


def is_valid_phone(phone):
    """valida que el teléfono sea un telefono"""
    return re.match(
        r'^[\d\s\+\-]+$',
        phone) is not None and len(
        re.sub(
            r'\D',
            '',
            phone)) >= 7


def allowed_file(filename):
    """Valida que la extension del del archivo es permitida"""
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpeg', 'jpg'}
    return '.' in filename and filename.rsplit(
        '.', 1)[1].lower() in ALLOWED_EXTENSIONS


def between_validate_dates(start_date, end_date):
    """Valida que las fechas ingresadas sean correctas"""
    errors = []
    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
        except ValueError:
            errors.append("Debe ingresar una fecha válida.")
            return errors
        if start_date_obj > datetime.today():
            errors.append(
                "La fecha de inicio no puede ser mayor que la fecha actual.")
    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError:
            errors.append("Debe ingresar una fecha válida.")
            return errors

    if start_date and end_date:
        if start_date_obj > end_date_obj:
            errors.append(
                "La fecha de inicio no puede ser mayor que la fecha final.")
        return errors


def validate_horse_data(data):
    """Valida los datos del caballo."""

    required_fields = [
        'name',
        'birth_date',
        'sex',
        'breed',
        'assigned_location']
    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(f"El campo '{field}' es obligatorio.")

    if not data['name'].strip():
        raise ValueError(
            "El campo 'name' no puede estar vacío o ser solo espacios.")

    if not data['breed'].strip():
        raise ValueError(
            "El campo 'breed' no puede estar vacío o ser solo espacios.")

    if 'birth_date' in data:
        birth_date = datetime.strptime(data['birth_date'], '%Y-%m-%d').date()
        if birth_date > datetime.utcnow().date():
            raise ValueError("La fecha de nacimiento no puede ser futura.")

    if 'acquisition_type' in data:
        if data['acquisition_type'] not in ['Compra', 'Donación']:
            raise ValueError(
                "El tipo de adquisición debe ser 'Compra' o 'Donación'.")

    valid_locations = ['CASJ', 'HLP', 'OTRO']
    if 'assigned_location' in data:
        if data['assigned_location'] not in valid_locations:
            raise ValueError(
                f"El campo 'assigned_location' debe ser uno de los siguientes: {
                    ', '.join(valid_locations)}.")


def validate_charge_data(data):
    """Valida los datos del cobro."""

    from src.core.models.employees import get_employee
    from src.core.models.jya import get_jya

    required_fields = [
        'jya_id',
        'payment_date',
        'payment_type_id',
        'amount',
        'employee_id']
    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(f"El campo '{field}' es obligatorio.")

    if 'jya_id' in data:
        jya = get_jya(data['jya_id'])
        if jya is None:
            raise ValueError(
                f"El JyA con ID {
                    data['jya_id']} no existe en la base de datos.")

    if 'employee_id' in data:
        employee = get_employee(data['employee_id'])
        if employee is None:
            raise ValueError(
                f"El empleado con ID {
                    data['employee_id']} no existe en la base de datos.")

    if 'amount' in data:
        amount = float(data['amount'])
        if amount <= 0:
            raise ValueError("El monto debe ser mayor que cero.")

    if 'payment_date' in data:
        payment_date = datetime.strptime(
            data['payment_date'], '%Y-%m-%d').date()
        if payment_date > datetime.utcnow().date():
            raise ValueError("La fecha de pago no puede ser futura.")


def validate_jya_data(data):
    """Valida los datos de un JyA."""

    required_fields = [
        'name',
        'lastname',
        'birthday',
        'place_of_birth',
        'address',
        'phone',
        'scholarship',
        'scholarship_rate',
        'insurance',
        'afilliate_number',
        'professional_incharge',
        'emergency_name',
        'emergency_phone',
        'emergency_relation']

    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(f"El campo '{field}' es obligatorio.")

    if 'birthday' in data:
        birth_date = datetime.strptime(data['birthday'], '%Y-%m-%d').date()
        if birth_date > datetime.utcnow().date():
            raise ValueError("La fecha de nacimiento no puede ser futura.")

    if not data['name'].strip():
        raise ValueError(
            "El campo 'name' no puede estar vacío o ser solo espacios.")

    if not data['lastname'].strip():
        raise ValueError(
            "El campo 'lastname' no puede estar vacío o ser solo espacios.")

    if int(data['scholarship_rate']) < 0 or int(
            data['scholarship_rate']) > 100:
        raise ValueError(
            "El campo 'scholarship_rate' debe estar entre 0 y 100.")

    if not data['phone'].strip():
        raise ValueError(
            "El campo 'phone' no puede estar vacío o ser solo espacios.")

    if not data['insurance_desc'].strip():
        raise ValueError("El campo 'insurance_desc' no puede estar vacío.")

    if not data['emergency_name'].strip():
        raise ValueError(
            "El campo 'emergency_name' no puede estar vacío o ser solo espacios.")

    if not data['emergency_phone'].strip():
        raise ValueError(
            "El campo 'emergency_phone' no puede estar vacío o ser solo espacios.")

    if not data['emergency_relation'].strip():
        raise ValueError(
            "El campo 'emergency_relation' no puede estar vacío o ser solo espacios.")


def validate_school_institution_data(data):
    """Valida los datos de una institución escolar."""

    required_fields = ['name', 'address', 'phone', 'year', 'remarks']

    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(f"El campo '{field}' es obligatorio.")

    if not data['name'].strip():
        raise ValueError(
            "El campo 'name' no puede estar vacío o ser solo espacios.")
    if not data['address'].strip():
        raise ValueError(
            "El campo 'address' no puede estar vacío o ser solo espacios.")

    if not data['phone'].strip():
        raise ValueError(
            "El campo 'phone' no puede estar vacío o ser solo espacios.")

    if not data['year'].isdigit() or len(data['year']) != 4:
        raise ValueError(
            "El campo 'year' debe ser un año válido de 4 dígitos.")

    if not data['remarks'].strip():
        raise ValueError(
            "El campo 'remarks' no puede estar vacío o ser solo espacios.")


def validate_family_member_data(data):
    """Valida los datos de un miembro de la familia."""

    required_fields = [
        'familiarity', 'name', 'lastname', 'dni', 'phone', 'address', 'email'
    ]

    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(f"El campo '{field}' es obligatorio.")

    if not data['name'].strip():
        raise ValueError(
            "El campo 'name' no puede estar vacío o ser solo espacios.")

    if not data['lastname'].strip():
        raise ValueError(
            "El campo 'lastname' no puede estar vacío o ser solo espacios.")

    if len(data['dni']) > 8:
        raise ValueError("El campo 'dni' debe tener 8 caracteres o menos")

    if not data['phone'].strip():
        raise ValueError(
            "El campo 'phone' no puede estar vacío o ser solo espacios.")

    if not data['address'].strip():
        raise ValueError(
            "El campo 'address' no puede estar vacío o ser solo espacios.")

    if '@' not in data['email'] or '.' not in data['email'].split('@')[-1]:
        raise ValueError(
            "El campo 'email' debe contener una dirección de correo electrónico válida.")

    if 'scholarship_level' in data and data['scholarship_level'] and not data['scholarship_level'].strip(
    ):
        raise ValueError(
            "El campo 'scholarship_level', si está presente, no puede estar vacío o ser solo espacios.")


def validate_article_data(data):
    """Valida los datos del artículo."""

    required_fields = [
        'title',
        'content',
        'user_id',
        'published_at',
        'summary']
    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(f"El campo '{field}' es obligatorio.")

    if 'title' in data:
        title = data['title'].strip()
        if len(title) < 5:
            raise ValueError("El título debe tener al menos 5 caracteres.")
        if len(title) > 50:
            raise ValueError("El título no puede exceder los 50 caracteres.")

    if 'content' in data:
        content = data['content'].strip()
        if len(content) < 20:
            raise ValueError("El contenido debe tener al menos 20 caracteres.")

    if 'user_id' in data:
        from src.core.models.users import get_user_by_id_or_email
        user = get_user_by_id_or_email(data['user_id'])
        if user is None:
            raise ValueError(
                f"El usuario con ID {
                    data['user_id']} no existe en la base de datos.")

    if 'published_at' in data:
        try:
            published_at = datetime.strptime(data['published_at'], '%Y-%m-%d').date()
        except ValueError:
            raise ValueError("El formato de la fecha de publicación es inválido. Use 'YYYY-MM-DD'.")
        if published_at > datetime.utcnow().date():
            raise ValueError("La fecha de publicación no puede ser futura.")
