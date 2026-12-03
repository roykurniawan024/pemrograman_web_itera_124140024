from json import JSONDecodeError

from marshmallow import ValidationError
from pyramid.view import view_config
from sqlalchemy.orm import joinedload

from ..models import Author, Book
from ..schemas import book_schema, book_update_schema, books_schema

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

@view_config(route_name='books', request_method='GET', renderer='json')
def get_books(request):
    query = (
        request.dbsession.query(Book)
        .options(joinedload(Book.author))
        .order_by(Book.id.asc())
    )

    search = request.params.get('search', '').strip()
    if search:
        pattern = f'%{search}%'
        query = query.filter(
            Book.title.ilike(pattern) | Book.isbn.ilike(pattern)
        )

    author_id_param = request.params.get('author_id')
    if author_id_param is not None and author_id_param.strip() != '':
        author_id = _parse_int_id(author_id_param)
        if author_id is None:
            request.response.status = 400
            return {
                'status': 'error',
                'message': 'Parameter author_id harus berupa bilangan bulat positif.',
            }
        query = query.filter(Book.author_id == author_id)

    books = query.all()
    return {
        'status': 'success',
        'total': len(books),
        'data': books_schema.dump(books),
    }

@view_config(route_name='books', request_method='POST', renderer='json')
def create_book(request):
    payload = _get_json_body(request)
    if payload is None:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Body request harus berupa JSON object yang valid.',
        }

    try:
        validated = book_schema.load(payload)
    except ValidationError as err:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Validasi gagal.',
            'errors': err.messages,
        }

    author = request.dbsession.get(Author, validated['author_id'])
    if not author:
        request.response.status = 404
        return {
            'status': 'error',
            'message': f"Author dengan ID {validated['author_id']} tidak ditemukan.",
        }

    existing_isbn = (
        request.dbsession.query(Book)
        .filter(Book.isbn == validated['isbn'])
        .first()
    )
    if existing_isbn:
        request.response.status = 409
        return {
            'status': 'error',
            'message': 'ISBN buku sudah terdaftar.',
        }

    book = Book(**validated)
    request.dbsession.add(book)
    request.dbsession.flush()
    request.dbsession.refresh(book)

    request.response.status = 201
    return {
        'status': 'success',
        'message': 'Buku berhasil dibuat.',
        'data': book_schema.dump(book),
    }

@view_config(route_name='book_detail', request_method='GET', renderer='json')
def get_book_detail(request):
    book_id = _parse_int_id(request.matchdict.get('id'))
    if book_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID buku tidak valid.'}

    book = (
        request.dbsession.query(Book)
        .options(joinedload(Book.author))
        .filter(Book.id == book_id)
        .first()
    )
    if not book:
        request.response.status = 404
        return {'status': 'error', 'message': 'Buku tidak ditemukan.'}

    return {
        'status': 'success',
        'data': book_schema.dump(book),
    }

@view_config(route_name='book_detail', request_method='PUT', renderer='json')
def update_book(request):
    book_id = _parse_int_id(request.matchdict.get('id'))
    if book_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID buku tidak valid.'}

    book = request.dbsession.get(Book, book_id)
    if not book:
        request.response.status = 404
        return {'status': 'error', 'message': 'Buku tidak ditemukan.'}

    payload = _get_json_body(request)
    if payload is None:
        request.response.status = 400
        return {
            'status': 'error',
            'message': 'Body request harus berupa JSON object yang valid.',
        }

    try:
        validated = book_update_schema.load(payload)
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

    if 'author_id' in validated:
        author = request.dbsession.get(Author, validated['author_id'])
        if not author:
            request.response.status = 404
            return {
                'status': 'error',
                'message': f"Author dengan ID {validated['author_id']} tidak ditemukan.",
            }

    if 'isbn' in validated and validated['isbn'] != book.isbn:
        existing_isbn = (
            request.dbsession.query(Book)
            .filter(Book.isbn == validated['isbn'], Book.id != book.id)
            .first()
        )
        if existing_isbn:
            request.response.status = 409
            return {
                'status': 'error',
                'message': 'ISBN buku sudah digunakan oleh buku lain.',
            }

    for key, value in validated.items():
        setattr(book, key, value)

    request.dbsession.flush()
    request.dbsession.refresh(book)

    return {
        'status': 'success',
        'message': 'Buku berhasil diperbarui.',
        'data': book_schema.dump(book),
    }

@view_config(route_name='book_detail', request_method='DELETE', renderer='json')
def delete_book(request):
    book_id = _parse_int_id(request.matchdict.get('id'))
    if book_id is None:
        request.response.status = 400
        return {'status': 'error', 'message': 'ID buku tidak valid.'}

    book = request.dbsession.get(Book, book_id)
    if not book:
        request.response.status = 404
        return {'status': 'error', 'message': 'Buku tidak ditemukan.'}

    request.dbsession.delete(book)
    request.dbsession.flush()

    return {
        'status': 'success',
        'message': f'Buku dengan ID {book_id} berhasil dihapus.',
    }