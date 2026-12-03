def includeme(config):
    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')

    config.add_route('authors', '/api/authors')
    config.add_route('author_detail', '/api/authors/{id}')
    config.add_route('author_books', '/api/authors/{id}/books')

    config.add_route('books', '/api/books')
    config.add_route('book_detail', '/api/books/{id}')