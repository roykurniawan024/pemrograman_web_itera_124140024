from pyramid.response import Response
from pyramid.view import view_config

@view_config(route_name='home', renderer='json')
def home_view(request):
    return {
        'status': 'success',
        'message': 'Library API berjalan dengan baik.',
        'endpoints': {
            'authors': '/api/authors',
            'author_detail': '/api/authors/{id}',
            'author_books': '/api/authors/{id}/books',
            'books': '/api/books',
            'book_detail': '/api/books/{id}',
        },
    }

@view_config(route_name='cors')
def cors_options_view(request):
    return Response(status=200)