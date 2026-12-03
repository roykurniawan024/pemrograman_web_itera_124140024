from library_api.views.default import home_view
from library_api.views.notfound import notfound_view

def test_home_view(app_request):
    info = home_view(app_request)
    assert app_request.response.status_int == 200
    assert info['status'] == 'success'
    assert 'endpoints' in info
    assert info['endpoints']['authors'] == '/api/authors'
    assert info['endpoints']['books'] == '/api/books'

def test_notfound_view(app_request):
    info = notfound_view(app_request)
    assert app_request.response.status_int == 404
    assert info['status'] == 'error'