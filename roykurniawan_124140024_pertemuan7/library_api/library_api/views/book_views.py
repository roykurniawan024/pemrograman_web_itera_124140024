from json import JSONDecodeError

from marshmallow import ValidationError
from pyramid.view import view_config

from ..schemas import book_schema, book_update_schema, books_schema
from ..services import AuthorService, BookService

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
    search = request.params.get('search', '').strip()
    author_id = None

    author_id_param = request.params.get('author_id')
    if author_id_param is not None and author_id_param.strip() != '':
        author_id = _parse_int_id(author_id_param)
        if author_id is None:
            request.response.status = 400
            return {
                'status': 'error',
                'message': 'Parameter author_id harus berupa bilangan bulat positif.',
            }

    books = BookService.get_all(
        request.dbsession,
        search=search,
        author_id=author_id,
    )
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

    author = AuthorService.get_by_id(request.dbsession, validated['author_id'])
    if not author:
        request.response.status = 404
        return {
            'status': 'error',
            'message': f"Author dengan ID {validated['author_id']} tidak ditemukan.",
        }

    if BookService.get_by_isbn(request.dbsession, validated['isbn']):
        request.response.status = 409
        return {
            'status': 'error',
            'message': 'ISBN buku sudah terdaftar.',
        }

    book = BookService.create(request.dbsession, validated)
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

    book = BookService.get_by_id(request.dbsession, book_id)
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

    book = BookService.get_by_id(request.dbsession, book_id)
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
        author = AuthorService.get_by_id(request.dbsession, validated['author_id'])
        if not author:
            request.response.status = 404
            return {
                'status': 'error',
                'message': f"Author dengan ID {validated['author_id']} tidak ditemukan.",
            }

    if 'isbn' in validated and validated['isbn'] != book.isbn:
        existing_isbn = BookService.get_by_isbn(
            request.dbsession,
            validated['isbn'],
            exclude_id=book.id,
        )
        if existing_isbn:
            request.response.status = 409
            return {
                'status': 'error',
                'message': 'ISBN buku sudah digunakan oleh buku lain.',
            }

    book = BookService.update(request.dbsession, book, validated)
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

    book = BookService.get_by_id(request.dbsession, book_id)
    if not book:
        request.response.status = 404
        return {'status': 'error', 'message': 'Buku tidak ditemukan.'}

    BookService.delete(request.dbsession, book)
    return {
        'status': 'success',
        'message': f'Buku dengan ID {book_id} berhasil dihapus.',
    }