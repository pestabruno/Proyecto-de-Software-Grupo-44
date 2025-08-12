from flask import render_template


def error_not_found(e):
    error = {
        "code": 404,
        "message": "Not Found",
        "description": "La URL requerida no fue encontrada en el servidor."
    }
    return render_template('error.html', error='404 Not Found',
                           description='Página no encontrada', message=error["description"]), 404


def error_forbidden(e):
    error = {
        "code": 403,
        "message": "Forbidden",
        "description": "No tienes permiso para acceder a esta página."
    }
    return render_template('error.html', error='403 Forbidden',
                           description='Acceso prohibido', message=error["description"]), 403


def error_internal_server(e):
    error = {
        "code": 500,
        "message": "Internal Server Error",
        "description": "Se ha producido un error en el servidor. Por favor, inténtelo más tarde."
    }
    return render_template('error.html', error='500 Internal Server Error',
                           description='Error interno del servidor', message=error["description"]), 500


def error_method_not_allowed(e):
    error = {
        "code": 405,
        "message": "Method Not Allowed",
        "description": "El método de solicitud no está permitido para esta URL."}
    return render_template('error.html', error='405 Method Not Allowed',
                           description='Método no permitido', message=error["description"]), 405


def error_bad_request(e):
    error = {
        "code": 400,
        "message": "Bad Request",
        "description": "La solicitud no pudo ser entendida por el servidor debido a una sintaxis incorrecta."
    }
    return render_template('error.html', error='400 Bad Request',
                           description='Solicitud incorrecta', message=error["description"]), 400
