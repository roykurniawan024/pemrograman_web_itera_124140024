import datetime

from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

from ..models import Mahasiswa

def _parse_id(raw_id):
    try:
        return int(raw_id)
    except ValueError:
        return None

@view_config(route_name='mahasiswa_list', renderer='json')
def mahasiswa_list(request):
    mahasiswas = (
        request.dbsession.query(Mahasiswa)
        .order_by(Mahasiswa.id.asc())
        .all()
    )
    return {'mahasiswas': [m.to_dict() for m in mahasiswas]}

@view_config(route_name='mahasiswa_detail', renderer='json')
def mahasiswa_detail(request):
    mahasiswa_id = _parse_id(request.matchdict['id'])
    if mahasiswa_id is None:
        return HTTPBadRequest(json_body={'error': 'ID mahasiswa harus berupa angka'})

    mahasiswa = request.dbsession.query(Mahasiswa).filter_by(id=mahasiswa_id).first()
    if mahasiswa is None:
        return HTTPNotFound(
            json_body={'error': f'Mahasiswa dengan ID {mahasiswa_id} tidak ditemukan'}
        )

    return {'mahasiswa': mahasiswa.to_dict()}

@view_config(route_name='mahasiswa_add', request_method='POST', renderer='json')
def mahasiswa_add(request):
    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    for field in ('nim', 'nama', 'jurusan'):
        if field not in json_data or not str(json_data[field]).strip():
            return HTTPBadRequest(json_body={'error': f'Field {field} wajib diisi!'})

    nim = str(json_data['nim']).strip()
    dbsession = request.dbsession
    if dbsession.query(Mahasiswa).filter_by(nim=nim).first():
        return HTTPBadRequest(json_body={'error': f"NIM '{nim}' sudah terdaftar"})

    tanggal_lahir = None
    if json_data.get('tanggal_lahir'):
        try:
            tanggal_lahir = datetime.datetime.fromisoformat(
                json_data['tanggal_lahir']
            ).date()
        except ValueError:
            return HTTPBadRequest(
                json_body={'error': 'Format tanggal lahir tidak valid. Gunakan YYYY-MM-DD'}
            )

    mahasiswa = Mahasiswa(
        nim=nim,
        nama=str(json_data['nama']).strip(),
        jurusan=str(json_data['jurusan']).strip(),
        tanggal_lahir=tanggal_lahir,
        alamat=json_data.get('alamat'),
    )

    dbsession.add(mahasiswa)
    dbsession.flush()

    return {'success': True, 'mahasiswa': mahasiswa.to_dict()}

@view_config(route_name='mahasiswa_update', request_method='PUT', renderer='json')
def mahasiswa_update(request):
    mahasiswa_id = _parse_id(request.matchdict['id'])
    if mahasiswa_id is None:
        return HTTPBadRequest(json_body={'error': 'ID mahasiswa harus berupa angka'})

    dbsession = request.dbsession
    mahasiswa = dbsession.query(Mahasiswa).filter_by(id=mahasiswa_id).first()
    if mahasiswa is None:
        return HTTPNotFound(
            json_body={'error': f'Mahasiswa dengan ID {mahasiswa_id} tidak ditemukan'}
        )

    try:
        json_data = request.json_body
    except ValueError:
        return HTTPBadRequest(json_body={'error': 'Payload JSON tidak valid'})

    if 'nim' in json_data:
        new_nim = str(json_data['nim']).strip()
        if not new_nim:
            return HTTPBadRequest(json_body={'error': 'Field nim tidak boleh kosong'})
        duplicate = (
            dbsession.query(Mahasiswa)
            .filter(Mahasiswa.nim == new_nim, Mahasiswa.id != mahasiswa_id)
            .first()
        )
        if duplicate:
            return HTTPBadRequest(json_body={'error': f"NIM '{new_nim}' sudah digunakan"})
        mahasiswa.nim = new_nim

    if 'nama' in json_data:
        mahasiswa.nama = str(json_data['nama']).strip()
    if 'jurusan' in json_data:
        mahasiswa.jurusan = str(json_data['jurusan']).strip()
    if 'alamat' in json_data:
        mahasiswa.alamat = json_data['alamat']

    if 'tanggal_lahir' in json_data:
        if json_data['tanggal_lahir']:
            try:
                mahasiswa.tanggal_lahir = datetime.datetime.fromisoformat(
                    json_data['tanggal_lahir']
                ).date()
            except ValueError:
                return HTTPBadRequest(
                    json_body={'error': 'Format tanggal lahir tidak valid. Gunakan YYYY-MM-DD'}
                )
        else:
            mahasiswa.tanggal_lahir = None

    return {'success': True, 'mahasiswa': mahasiswa.to_dict()}

@view_config(route_name='mahasiswa_delete', request_method='DELETE', renderer='json')
def mahasiswa_delete(request):
    mahasiswa_id = _parse_id(request.matchdict['id'])
    if mahasiswa_id is None:
        return HTTPBadRequest(json_body={'error': 'ID mahasiswa harus berupa angka'})

    dbsession = request.dbsession
    mahasiswa = dbsession.query(Mahasiswa).filter_by(id=mahasiswa_id).first()
    if mahasiswa is None:
        return HTTPNotFound(
            json_body={'error': f'Mahasiswa dengan ID {mahasiswa_id} tidak ditemukan'}
        )

    dbsession.delete(mahasiswa)
    return {'success': True, 'message': f'Mahasiswa dengan ID {mahasiswa_id} berhasil dihapus'}