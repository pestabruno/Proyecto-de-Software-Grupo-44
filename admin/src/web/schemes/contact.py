from marshmallow import Schema, fields
from marshmallow.validate import Length, Email


class ContactSchema(Schema):
    id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    body = fields.Str(required=True, validate=Length(max=255))
    name = fields.Str(required=True, validate=Length(max=50))
    mail = fields.Email(required=True, validate=[Length(max=255), Email()])

    status = fields.Boolean(dump_only=True)


contact_schema = ContactSchema()
contacts_schema = ContactSchema(many=True)
