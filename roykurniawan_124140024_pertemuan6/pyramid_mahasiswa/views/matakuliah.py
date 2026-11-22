from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

from ..models import Matakuliah

def _parse_id(raw_id):
    try:
        return int(raw_id)
    except ValueError:
        return None

def _is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0

@view_config(route_name='matakuliah_list', renderer='json')
def matakuliah_list(request):
    matakuliahs = (
        request.dbsession.query(Matakuliah)
        .order_by(Matakuliah.id.asc())
        .all()
    )
    return {'matakuliahs': [mk.to_dict() for mk in matakuliahs]}

@view_config(route_name='matakuliah_detail', renderer='json')
def matakuliah_detail(request):
    mk_id = _parse_id(request.matchdict['id'])
    if mk_id is None:
        return HTTPBadRequest(json_body={'error': 'ID matakuliah harus berupa angka'})

    matakuliah = request.dbsession.query(Matakuliah).filter_by(id=mk_id).first()
    if matakuliah is None:
        return HTTPNotFound(
            json_body={'error': f'Matakuliah dengan ID {mk_id} tidak ditemukan'}
        )

    return {'matakuliah': matakuliah.to_dict()}

@view_config(route_name='matakuliah_add', request_method='POST', renderer='json')
def matakuliah_add(request):
    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    for field in ('kode_mk', 'nama_mk', 'sks', 'semester'):
        if field not in json_data or json_data[field] in (None, ''):
            return HTTPBadRequest(json_body={'error': f'Field {field} wajib diisi!'})

    for int_field in ('sks', 'semester'):
        if not _is_positive_int(json_data[int_field]):
            return HTTPBadRequest(
                json_body={'error': f'Field {int_field} harus berupa integer positif'}
            )

    kode_mk = str(json_data['kode_mk']).strip()
    nama_mk = str(json_data['nama_mk']).strip()

    dbsession = request.dbsession
    if dbsession.query(Matakuliah).filter_by(kode_mk=kode_mk).first():
        return HTTPBadRequest(
            json_body={'error': f"Kode mata kuliah '{kode_mk}' sudah terdaftar"}
        )

    matakuliah = Matakuliah(
        kode_mk=kode_mk,
        nama_mk=nama_mk,
        sks=json_data['sks'],
        semester=json_data['semester'],
    )

    dbsession.add(matakuliah)
    dbsession.flush()

    return {'success': True, 'matakuliah': matakuliah.to_dict()}

@view_config(route_name='matakuliah_update', request_method='PUT', renderer='json')
def matakuliah_update(request):
    mk_id = _parse_id(request.matchdict['id'])
    if mk_id is None:
        return HTTPBadRequest(json_body={'error': 'ID matakuliah harus berupa angka'})

    dbsession = request.dbsession
    matakuliah = dbsession.query(Matakuliah).filter_by(id=mk_id).first()
    if matakuliah is None:
        return HTTPNotFound(
            json_body={'error': f'Matakuliah dengan ID {mk_id} tidak ditemukan'}
        )

    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    if 'kode_mk' in json_data:
        new_kode = str(json_data['kode_mk']).strip()
        if not new_kode:
            return HTTPBadRequest(json_body={'error': 'Field kode_mk tidak boleh kosong'})
        duplicate = (
            dbsession.query(Matakuliah)
            .filter(Matakuliah.kode_mk == new_kode, Matakuliah.id != mk_id)
            .first()
        )
        if duplicate:
            return HTTPBadRequest(
                json_body={'error': f"Kode mata kuliah '{new_kode}' sudah digunakan"}
            )
        matakuliah.kode_mk = new_kode

    if 'nama_mk' in json_data:
        new_nama = str(json_data['nama_mk']).strip()
        if not new_nama:
            return HTTPBadRequest(json_body={'error': 'Field nama_mk tidak boleh kosong'})
        matakuliah.nama_mk = new_nama

    for int_field in ('sks', 'semester'):
        if int_field in json_data:
            if not _is_positive_int(json_data[int_field]):
                return HTTPBadRequest(
                    json_body={'error': f'Field {int_field} harus berupa integer positif'}
                )
            setattr(matakuliah, int_field, json_data[int_field])

    return {'success': True, 'matakuliah': matakuliah.to_dict()}

@view_config(route_name='matakuliah_delete', request_method='DELETE', renderer='json')
def matakuliah_delete(request):
    mk_id = _parse_id(request.matchdict['id'])
    if mk_id is None:
        return HTTPBadRequest(json_body={'error': 'ID matakuliah harus berupa angka'})

    dbsession = request.dbsession
    matakuliah = dbsession.query(Matakuliah).filter_by(id=mk_id).first()
    if matakuliah is None:
        return HTTPNotFound(
            json_body={'error': f'Matakuliah dengan ID {mk_id} tidak ditemukan'}
        )

    dbsession.delete(matakuliah)
    return {'success': True, 'message': f'Matakuliah dengan ID {mk_id} berhasil dihapus'}