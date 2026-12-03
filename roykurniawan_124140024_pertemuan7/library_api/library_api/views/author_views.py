from json import JSONDecodeError

from marshmallow import ValidationError
from pyramid.view import view_config

from ..models import Author
from ..schemas import (
    author_schema,
    author_update_schema,
    authors_schema,
    books_schema,
)

def _parse_int_id(raw_id):
    try:
        value = int(raw_id)
        return value if value > 0 else None
    except (TypeError, ValueError):
        return None

def _get_json_body(request):
    try:
        data = request.json_body
    except (JSONDecodeError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    return data

@view_config(route_name='authors', request_method='GET', renderer='json')
def get_authors(request):
    query = request.dbsession.query(Author).order_by(Author.id.asc())

    search = request.params.get('search', '').strip()
    if search:
        pattern = f'%{search}%'
        query = query.filter(
            Author.name.ilike(pattern) | Author.email.ilike(pattern)
        )

    authors = query.all()
    return {
        'status': 'success',
        'total': len(authors),
        'data': authors_schema.dump(authors),
    }

@view_config(route_name='authors', request_method='POST', renderer='json')
def create_author(request):
    payload = _get_json_body(request)
    if payload is None:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Body request harus berupa JSON object yang valid.',
        }

    try:
        validated = author_schema.load(payload)
    except ValidationError as err:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Validasi gagal.',
            'errors': err.messages,
        }

    existing = (
        request.dbsession.query(Author)
        .filter(Author.email == validated['email'])
        .first()
    )
    if existing:
        request.response.status = 409
        return {
            'status': 'error',
            'message': 'Email author sudah terdaftar.',
        }

    author = Author(**validated)
    request.dbsession.add(author)
    request.dbsession.flush()
    request.dbsession.refresh(author)

    request.response.status = 201
    return {
        'status': 'success',
        'message': 'Author berhasil dibuat.',
        'data': author_schema.dump(author),
    }

@view_config(route_name='author_detail', request_method='GET', renderer='json')
def get_author_detail(request):
    author_id = _parse_int_id(request.matchdict.get('id'))
    if author_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID author tidak valid.'}

    author = request.dbsession.get(Author, author_id)
    if not author:
        request.response.status = 404
        return {'status': 'error', 'message': 'Author tidak ditemukan.'}

    data = author_schema.dump(author)
    data['books'] = books_schema.dump(author.books)
    return {
        'status': 'success',
        'data': data,
    }

@view_config(route_name='author_detail', request_method='PUT', renderer='json')
def update_author(request):
    author_id = _parse_int_id(request.matchdict.get('id'))
    if author_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID author tidak valid.'}

    author = request.dbsession.get(Author, author_id)
    if not author:
        request.response.status = 404
        return {'status': 'error', 'message': 'Author tidak ditemukan.'}

    payload = _get_json_body(request)
    if payload is None:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Body request harus berupa JSON object yang valid.',
        }

    try:
        validated = author_update_schema.load(payload)
    except ValidationError as err:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Validasi gagal.',
            'errors': err.messages,
        }

    if not validated:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Minimal satu field harus dikirim untuk diperbarui.',
        }

    if 'email' in validated and validated['email'] != author.email:
        existing = (
            request.dbsession.query(Author)
            .filter(Author.email == validated['email'], Author.id != author.id)
            .first()
        )
        if existing:
            request.response.status = 409
            return {
                'status': 'error',
                'message': 'Email author sudah digunakan oleh author lain.',
            }

    for key, value in validated.items():
        setattr(author, key, value)

    request.dbsession.flush()
    request.dbsession.refresh(author)

    return {
        'status': 'success',
        'message': 'Author berhasil diperbarui.',
        'data': author_schema.dump(author),
    }

@view_config(route_name='author_detail', request_method='DELETE', renderer='json')
def delete_author(request):
    author_id = _parse_int_id(request.matchdict.get('id'))
    if author_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID author tidak valid.'}

    author = request.dbsession.get(Author, author_id)
    if not author:
        request.response.status = 404
        return {'status': 'error', 'message': 'Author tidak ditemukan.'}

    request.dbsession.delete(author)
    request.dbsession.flush()

    return {
        'status': 'success',
        'message': f'Author dengan ID {author_id} berhasil dihapus.',
    }

@view_config(route_name='author_books', request_method='GET', renderer='json')
def get_author_books(request):
    author_id = _parse_int_id(request.matchdict.get('id'))
    if author_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID author tidak valid.'}

    author = request.dbsession.get(Author, author_id)
    if not author:
        request.response.status = 404
        return {'status': 'error', 'message': 'Author tidak ditemukan.'}

    return {
        'status': 'success',
        'author': author_schema.dump(author),
        'total_books': len(author.books),
        'data': books_schema.dump(author.books),
    }