from flask import Blueprint, jsonify, request
from src.core.models.contacts import create_contact
from src.web.schemes.contact import contact_schema
from marshmallow import ValidationError
import logging

contact_api_blueprint = Blueprint(
    'contact_api',
    __name__,
    url_prefix="/api/contacts")


@contact_api_blueprint.route("/", methods=['POST'])
def create_contact_route():
    json_data = request.get_json()
    logging.info(f"Received data: {json_data}")  # Log received data

    if not json_data:
        return jsonify({"error": "No se enviaron datos"}), 400

    try:
        # Validate the data with the schema
        data = contact_schema.load(json_data)
    except ValidationError as err:
        logging.error(
            f"Validation error: {
                err.messages}")  # Log validation errors
        return jsonify({"error": err.messages}), 400

    try:
        print(data)
        contact = create_contact(**data)
        print(contact)
        return jsonify({
            "status": "success",
            "data": contact_schema.dump(contact)
        }), 201
    except Exception as e:
        logging.error(
            f"Error creating contact: {
                str(e)}")  # Log any other errors
        return jsonify({"error": str(e)}), 500
