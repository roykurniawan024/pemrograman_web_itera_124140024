from marshmallow import Schema, fields, pre_load, validate

from .author_schema import AuthorSchema

class BookSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(
        required=True,
        validate=validate.Length(
            min=1,
            max=200,
            error='Judul buku harus terdiri dari 1 sampai 200 karakter.',
        ),
    )
    isbn = fields.Str(
        required=True,
        validate=validate.Length(
            min=10,
            max=32,
            error='ISBN harus terdiri dari 10 sampai 32 karakter.',
        ),
    )
    published_year = fields.Int(
        required=True,
        validate=validate.Range(
            min=1000,
            max=2100,
            error='Tahun terbit harus berada di antara 1000 sampai 2100.',
        ),
    )
    stock = fields.Int(
        load_default=0,
        validate=validate.Range(
            min=0,
            error='Stok buku tidak boleh kurang dari 0.',
        ),
    )
    author_id = fields.Int(
        required=True,
        validate=validate.Range(
            min=1,
            error='ID author harus berupa bilangan bulat positif.',
        ),
    )
    author = fields.Nested(
        AuthorSchema(only=('id', 'name', 'email')),
        dump_only=True,
    )
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def strip_strings(self, data, **kwargs):
        if isinstance(data, dict):
            cleaned = dict(data)
            for key in ('title', 'isbn'):
                if isinstance(cleaned.get(key), str):
                    cleaned[key] = cleaned[key].strip()
            return cleaned
        return data