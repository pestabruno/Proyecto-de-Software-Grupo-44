from faker import Faker
from random import choice, randint

from datetime import datetime, timedelta
from src.core.models.users import hash_password
from src.core.models.payments.payment import Payment
from src.core.models.roles.role import Role
from .database import db
from src.core.models.users.user import User
from src.core.models.employees.employee import Employee
from src.core.models.professions.profession import Profession
from src.core.models.institution_jobs.institution_job import InstitutionJob
from src.core.models.employees.professions.employee_profession import employee_profession
from src.core.models.employees.institution_jobs.institution_job import employee_institution_job
from src.core.models.horses.horse import Horse
from src.core.models.horses.horses_employees.relation_horses_employees import horses_employees
from src.core.models.jya.jya import JyA
from src.core.models.employees.emergency_contact.emergency_contact import EmergencyContact
from src.core.models.payments.payment_type import PaymentType
from src.core.models.permissions.permission import Permission
from src.core.models.documents.document_type.document_type import DocumentType
from src.core.models.articles.article import Article
from src.core.models.contacts.contact import Contact

fake = Faker()

# Crear Profesiones


def seed_professions():
    professions = [
        'Psicólogo/a', 'Psicomotricista', 'Médico/a', 'Kinesiólogo/a',
        'Terapista Ocupacional', 'Psicopedagogo/a', 'Docente', 'Profesor',
        'Fonoaudiólogo/a', 'Veterinario/a'
    ]
    profession_objs = [Profession(name=prof) for prof in professions]
    db.session.add_all(profession_objs)
    db.session.commit()

# Crear trabajos institucionales


def seed_institution_jobs():
    jobs = [
        'Administrativo/a',
        'Terapeuta',
        'Conductor',
        'Auxiliar de pista',
        'Herrero',
        'Veterinario',
        'Entrenador de Caballos',
        'Domador',
        'Profesor de Equitación',
        'Docente de Capacitación',
        'Auxiliar de mantenimiento']
    job_objs = [InstitutionJob(position=job) for job in jobs]
    db.session.add_all(job_objs)
    db.session.commit()

# Crear tipos de pago


def seed_payment_types():
    types = [
        'Honorarios',
        'Proveedor',
        'Gastos Varios',
        'Transferencia',
        'Tarjeta de Crédito',
        'Tarjeta de Débito',
        'Efectivo']

    py_types = [PaymentType(name=type) for type in types]
    db.session.add_all(py_types)
    db.session.commit()

# Crear los permisos


def seed_permissions():
    modules = [
        'user',
        'team',
        'ecuestre',
        'payment',
        'jya',
        'charges',
        'articles',
        'reports',
        'contacts']
    actions = ['index', 'show', 'new', 'update', 'destroy']

    for module in modules:
        for action in actions:
            permission_name = f"{module}_{action}"
            permission = Permission(name=permission_name)
            db.session.add(permission)

    db.session.commit()

# Crear los roles


def seed_roles():
    roles = [
        'System Admin',
        'Administración',
        'Técnica',
        'Ecuestre',
        'Voluntariado']

    for role_name in roles:
        role = Role(name=role_name)
        db.session.add(role)

    db.session.commit()

# seeds para asignar los permisos a los roles


def assign_permissions_to_roles():

    role_permissions = {
        'System Admin': 'all',
        'Administración': {
            'team': ['index', 'show', 'update', 'new', 'destroy'],
            'payment': ['index', 'show', 'update', 'new', 'destroy'],
            'jya': ['index', 'show', 'update', 'new', 'destroy'],
            'charges': ['index', 'show', 'update', 'new', 'destroy'],
            'ecuestre': ['index', 'show'],
            'articles': ['index', 'show', 'update', 'new', 'destroy'],
            'reports': ['index', 'show'],
            'contacts': ['index', 'show', 'update', 'new', 'destroy'],
        },
        'Técnica': {
            'jya': ['index', 'show', 'update', 'new', 'destroy'],
            'charges': ['index', 'show'],
            'ecuestre': ['index', 'show'],
            'reports': ['index', 'show'],
        },
        'Ecuestre': {
            'jya': ['index', 'show'],
            'ecuestre': ['index', 'show', 'update', 'new', 'destroy'],
        },
        'Voluntariado': {},
    }

    for role_name, permissions in role_permissions.items():
        role = Role.query.filter_by(name=role_name).first()

        if permissions == 'all':
            all_permissions = Permission.query.all()
            role.permissions = all_permissions
        else:
            for module, actions in permissions.items():
                for action in actions:
                    permission_name = f"{module}_{action}"
                    permission = Permission.query.filter_by(
                        name=permission_name).first()
                    if permission:
                        role.permissions.append(permission)

        db.session.add(role)

    db.session.commit()

# Crear Usuarios y Empleados


def seed_users_employees(num_employees=50):

    # Empleados sin relación con usuarios
    for _ in range(num_employees):
        try:
            employee = Employee(
                name=fake.first_name(),
                lastname=fake.last_name(),
                dni=fake.unique.random_number(digits=8),
                address=fake.address(),
                locality=fake.city(),
                phone=fake.phone_number(),
                email=fake.email(),
                start_date=fake.date_this_decade(),
                end_date=None,
                insurance=fake.company(),
                affiliate_number=fake.unique.random_number(digits=10),
                condition=choice(['activo', 'inactivo']),
                active=True
            )
            db.session.add(employee)

            # Relacionar profesiones aleatorias sin duplicados
            professions = Profession.query.all()
            selected_professions = set(
                [choice(professions) for _ in range(randint(1, 3))])
            for profession in selected_professions:
                if profession not in employee.professions:
                    employee.professions.append(profession)

            # Relacionar trabajos institucionales aleatorios sin duplicados
            institution_jobs = InstitutionJob.query.all()
            selected_jobs = set([choice(institution_jobs)
                                for _ in range(randint(1, 3))])
            for job in selected_jobs:
                if job not in employee.institution_jobs:
                    employee.institution_jobs.append(job)

            # Crear contactos de emergencia aleatorios (1 a 4 contactos por
            # empleado)
            for _ in range(randint(1, 4)):
                emergency_contact = EmergencyContact(
                    name=fake.name(),
                    phone=fake.phone_number(),
                    employee=employee
                )
                db.session.add(emergency_contact)

        except Exception as e:
            print(f"Error al crear empleado sin usuario: {str(e)}")
            db.session.rollback()  # Deshacer la sesión actual para continuar

    db.session.commit()


def seed_horses(num_horses=50):

    coat_colors = [
        'Negro',
        'Blanco',
        'Marrón',
        'Gris',
        'Bayo',
        'Alazán',
        'Tordillo']
    breeds = [
        'Pura Raza Española',
        'Cuarto de Milla',
        'Criollo',
        'Frisón',
        'Árabe',
        'Silla Argentino']
    ja_types = [
        'Hipoterapia',
        'Monta Terapéutica',
        'Deporte Ecuestre Adaptado',
        'Actividades Recreativas',
        'Equitación']
    acquisition_types = ['Donación', 'Compra']
    assigned_locations = ['CASJ', 'HLP', 'OTRO']

    for _ in range(num_horses):
        try:
            horse = Horse(
                name=fake.first_name(),  # Puedes usar un nombre generado o una combinación creativa
                birth_date=fake.date_of_birth(minimum_age=1, maximum_age=20),
                sex=choice(['Macho', 'Hembra']),
                breed=choice(breeds),
                coat_color=choice(coat_colors),
                acquisition_type=choice(acquisition_types),
                entry_date=fake.date_this_decade(),
                assigned_location=choice(assigned_locations),
                ja_types=choice(ja_types)
            )
            db.session.add(horse)

        except Exception as e:
            print(f"Error al crear caballo: {str(e)}")
            db.session.rollback()  # Deshacer la sesión actual para continuar

    db.session.commit()


def seed_document_types():
    document_types = [
        'Copia DNI',
        'CV Actualizado',
        'Registro Veterinario',
        'Carga de Imágenes',
        'Informe de Evolución',
        'Planificación de Entrenamiento',
        'Ficha General',
        'Título',
        'Otros',
        'Entrevista',
        'Evaluación',
        'Planificaciones',
        'Evolución',
        'Crónicas',
        'Documental']
    for doc_type in document_types:
        document = DocumentType(name=doc_type)
        db.session.add(document)

    db.session.commit()

# Crear Usuarios


def seed_users(num_users=50):
    try:
        # Crear el usuario System Admin
        admin_user = User(
            alias="admin",
            email="admin@admin.com",
            password=hash_password("admin1"),
            # Generar el hash de la contraseña 'admin1'
            status=True,  # Usuario activo
            role_id=1,  # Rol de System Admin
            created_at=fake.date_time_this_year(),
            updated_at=fake.date_time_this_year(),
        )
        db.session.add(admin_user)

        # Crear los usuarios aleatorios
        roles = Role.query.all()
        for _ in range(num_users):
            try:
                random_user = User(
                    alias=fake.user_name(),
                    email=fake.unique.email(),
                    # Generar un hash para la contraseña
                    password=hash_password("default_password"),
                    # Estado aleatorio (activo/inactivo)
                    status=choice([True, False]),
                    # Asignar un rol aleatorio
                    role_id=choice([role.id for role in roles]),
                    created_at=fake.date_time_this_year(),
                    updated_at=fake.date_time_this_year(),
                )
                db.session.add(random_user)

            except Exception as e:
                print(f"Error al crear usuario aleatorio: {str(e)}")

        # Confirmar los cambios
        db.session.commit()
        print("Usuario System Admin y usuarios aleatorios creados correctamente")

    except Exception as e:
        print(f"Error al crear usuarios: {str(e)}")
        db.session.rollback()


def seed_jya(num_records=50):
    jya_data = []
    family_relation = ['Madre', 'Padre', 'Tío', 'Tía', 'Otro']

    for _ in range(num_records):
        try:
            jya_record = JyA(
                name=fake.first_name(),
                lastname=fake.last_name(),
                dni=fake.unique.random_number(digits=8),
                birthday=fake.date_of_birth(minimum_age=18, maximum_age=65),
                place_of_birth=fake.city(),
                address=fake.address(),
                phone=fake.phone_number(),
                scholarship=choice([True, False]),
                scholarship_rate=randint(0, 100) if choice(
                    [True, False]) else 0,
                handicapped_certificate=choice([True, False]),
                handicapped_reason=fake.text(
                    max_nb_chars=50) if choice([True, False]) else '',
                CUA_apply=choice([True, False]),
                CUA_desc=fake.text(max_nb_chars=50) if choice(
                    [True, False]) else '',
                pension_benefit=choice([True, False]),
                pension_desc=fake.text(max_nb_chars=50) if choice(
                    [True, False]) else '',
                insurance=fake.company(),
                # Genera un número de afiliado aleatorio de 8 dígitos
                afilliate_number=randint(10000000, 99999999),
                curatela=choice([True, False]),
                # Descripción del seguro, puede ajustarse según las necesidades
                insurance_desc=fake.text(max_nb_chars=50),
                professional_incharge=fake.text(max_nb_chars=25),
                emergency_name=fake.first_name(),
                emergency_phone=fake.phone_number(),
                emergency_relation=choice(family_relation)
            )

            jya_data.append(jya_record)
            db.session.add(jya_record)
        except Exception as e:
            print(f"Error al crear JyA: {str(e)}")
            db.session.rollback()

    db.session.commit()


def clean_data():
    db.session.query(User).filter(User.id != 1).delete()

    relation_tables = [
        employee_institution_job,
        employee_profession,
        horses_employees]

    for table in relation_tables:
        try:
            db.session.query(table).delete()
        except Exception as e:
            print(f"Error al limpiar tabla {table}: {str(e)}")
            db.session.rollback()

    tables_to_clear = [Employee, Profession, InstitutionJob, Horse, JyA]

    for table in tables_to_clear:
        try:
            db.session.query(table).delete()
        except Exception as e:
            print(f"Error al limpiar tabla {table}: {str(e)}")
            db.session.rollback()

    try:
        db.session.commit()
        print("Datos limpiados correctamente.")
    except Exception as e:
        print(f"Error al hacer commit: {str(e)}")
        db.session.rollback()


def seed_articles(num_articles=50):
    users = User.query.all()
    statuses = ['Borrador', 'Publicado', 'Archivado']

    for _ in range(num_articles):
        published_at = fake.date_time_this_year()
        title = fake.sentence(nb_words=6, variable_nb_words=True)
        title = title[:50] if len(title) > 50 else title
        article = Article(
            published_at=published_at,
            created_at=published_at -
            timedelta(
                days=fake.random_int(
                    min=1,
                    max=30)),
            updated_at=published_at +
            timedelta(
                days=fake.random_int(
                    min=0,
                    max=10)),
            title=title,
            summary=fake.paragraph(
                nb_sentences=3,
                variable_nb_sentences=True),
            user_id=choice(users).id if users else None,
            content=fake.text(
                max_nb_chars=100),
            status=choice(statuses))
        db.session.add(article)

    try:
        db.session.commit()
        print(f"{num_articles} artículos creados correctamente.")
    except Exception as e:
        print(f"Error al crear artículos: {str(e)}")
        db.session.rollback()


fake = Faker()


def seed_contacts(num_contacts=50):
    try:
        # Eliminar contactos existentes para evitar duplicados
        Contact.query.delete()

        # Crear contactos aleatorios
        for _ in range(num_contacts):
            try:
                random_contact = Contact(
                    name=fake.name(),
                    mail=fake.unique.email(),
                    # Cuerpo del mensaje aleatorio (hasta 200 caracteres)
                    body=fake.text(max_nb_chars=200),
                    # Estado aleatorio (activo/inactivo)
                    status=choice([True, False]),
                    created_at=fake.date_time_this_year(),
                    updated_at=fake.date_time_this_year(),
                    comment=fake.sentence(nb_words=10) if choice(
                        [True, False]) else None  # Comentario opcional
                )
                db.session.add(random_contact)

            except Exception as e:
                print(f"Error al crear contacto aleatorio: {str(e)}")

        # Confirmar los cambios
        db.session.commit()
        print(f"{num_contacts} contactos creados correctamente.")

    except Exception as e:
        db.session.rollback()
        print(f"Error al ejecutar el seed: {str(e)}")


def run_seeds():
    # Primero limpiamos todos los datos
    clean_data()

    # Crear datos básicos utilizados por otros
    seed_professions()  # Crear profesiones
    seed_institution_jobs()  # Crear trabajos institucionales
    seed_payment_types()  # Crear tipos de pago
    seed_permissions()  # Crear permisos
    seed_roles()  # Crear roles

    # Asignar permisos a roles
    assign_permissions_to_roles()

    # Crear datos principales(empleados, caballos, usuarios y J&A)
    seed_users(50)  # Crear usuarios
    # Crear empleados y relaciones con profesiones y trabajos institucionales
    seed_users_employees(50)
    seed_horses(50)  # Crear caballos
    seed_jya(50)  # Crear registros de J&A
    seed_document_types()  # Crear tipos de documentos

    # Se borra despues, es solo para probar
    seed_articles(100)
    seed_contacts(50)
    db.session.commit()
