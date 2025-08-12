from marshmallow import Schema, fields
from marshmallow.validate import Length


class ArticleSchema(Schema):
    id = fields.Int(dump_only=True)
    published_at = fields.DateTime(required=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    title = fields.Str(required=True, validate=Length(max=50))
    summary = fields.Str(required=True, validate=Length(max=255))
    user_id = fields.Int()
    status = fields.Str(required=True, validate=Length(max=255))
    content = fields.Str(required=True, validate=Length(max=255))


article_schema = ArticleSchema()
articles_schema = ArticleSchema(many=True)
