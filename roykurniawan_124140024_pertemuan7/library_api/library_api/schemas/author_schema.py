from marshmallow import Schema, fields, pre_load, validate

class AuthorSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(
            min=2,
            max=120,
            error='Nama author harus terdiri dari 2 sampai 120 karakter.',
        ),
    )
    email = fields.Email(
        required=True,
        error_messages={'invalid': 'Format email tidak valid.'},
        validate=validate.Length(
            max=150,
            error='Email maksimal 150 karakter.',
        ),
    )
    bio = fields.Str(allow_none=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def strip_strings(self, data, **kwargs):
        if isinstance(data, dict):
            cleaned = dict(data)
            for key in ('name', 'email', 'bio'):
                if isinstance(cleaned.get(key), str):
                    cleaned[key] = cleaned[key].strip()
            return cleaned
        return data