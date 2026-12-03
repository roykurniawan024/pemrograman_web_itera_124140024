def test_root_endpoint(testapp):
    res = testapp.get('/', status=200)
    assert res.json['status'] == 'success'
    assert res.json['endpoints']['authors'] == '/api/authors'
    assert res.json['endpoints']['books'] == '/api/books'

def test_notfound(testapp):
    res = testapp.get('/api/halaman-kosong', status=404)
    assert res.json['status'] == 'error'

def test_author_crud(testapp):
    res = testapp.post_json(
        '/api/authors',
        {
            'name': 'Hendra Wijaya',
            'email': 'hendra.wijaya@mail.id',
            'bio': 'Penulis buku pemrograman',
        },
        status=201,
    )
    author_id = res.json['data']['id']
    assert res.json['data']['name'] == 'Hendra Wijaya'

    res_err = testapp.post_json(
        '/api/authors',
        {'name': 'H', 'email': 'salah-format'},
        status=400,
    )
    assert res_err.json['status'] == 'error'
    assert 'errors' in res_err.json

    testapp.post_json(
        '/api/authors',
        {'name': 'Hendra Lain', 'email': 'hendra.wijaya@mail.id'},
        status=409,
    )

    res_list = testapp.get('/api/authors', status=200)
    assert res_list.json['total'] >= 1

    res_detail = testapp.get(f'/api/authors/{author_id}', status=200)
    assert res_detail.json['data']['email'] == 'hendra.wijaya@mail.id'

    res_upd = testapp.put_json(
        f'/api/authors/{author_id}',
        {'bio': 'Penulis buku sistem informasi'},
        status=200,
    )
    assert res_upd.json['data']['bio'] == 'Penulis buku sistem informasi'

    testapp.delete(f'/api/authors/{author_id}', status=200)
    testapp.get(f'/api/authors/{author_id}', status=404)

def test_book_crud(testapp):
    res_author = testapp.post_json(
        '/api/authors',
        {'name': 'Dian Pratama', 'email': 'dian.pratama@mail.id'},
        status=201,
    )
    author_id = res_author.json['data']['id']

    res_book = testapp.post_json(
        '/api/books',
        {
            'title': 'Dasar Basis Data Relasional',
            'isbn': '9786028519120',
            'published_year': 2021,
            'stock': 5,
            'author_id': author_id,
        },
        status=201,
    )
    book_id = res_book.json['data']['id']
    assert res_book.json['data']['author']['id'] == author_id

    testapp.post_json(
        '/api/books',
        {
            'title': 'Dasar Basis Data Edisi 2',
            'isbn': '9786028519120',
            'published_year': 2022,
            'stock': 2,
            'author_id': author_id,
        },
        status=409,
    )

    res_filter = testapp.get(f'/api/books?author_id={author_id}', status=200)
    assert res_filter.json['total'] == 1

    res_rel = testapp.get(f'/api/authors/{author_id}/books', status=200)
    assert res_rel.json['total_books'] == 1
    assert res_rel.json['data'][0]['title'] == 'Dasar Basis Data Relasional'

    res_upd = testapp.put_json(
        f'/api/books/{book_id}',
        {'stock': 9},
        status=200,
    )
    assert res_upd.json['data']['stock'] == 9

    testapp.delete(f'/api/books/{book_id}', status=200)
    testapp.get(f'/api/books/{book_id}', status=404)