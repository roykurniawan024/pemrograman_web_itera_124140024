import argparse
import sys
from datetime import date

from pyramid.paster import bootstrap, setup_logging
from sqlalchemy.exc import OperationalError

from .. import models

def setup_models(dbsession):
    daftar_mahasiswa = [
        models.Mahasiswa(
            nim='124140024',
            nama='Roy Kurniawan',
            jurusan='Teknik Informatika',
            tanggal_lahir=date(2005, 6, 22),
            alamat='Jl. Merdeka No. 123, Lampung Selatan',
        ),
        models.Mahasiswa(
            nim='124130010',
            nama='Rofik Asidiqi',
            jurusan='Sains Data',
            tanggal_lahir=date(2001, 8, 22),
            alamat='Jl. Mawar No. 45, Bandar Lampung',
        ),
    ]

    for mhs in daftar_mahasiswa:
        if not dbsession.query(models.Mahasiswa).filter_by(nim=mhs.nim).first():
            dbsession.add(mhs)

    daftar_matakuliah = [
        models.Matakuliah(
            kode_mk='IF2110',
            nama_mk='Algoritma dan Struktur Data',
            sks=4,
            semester=3,
        ),
        models.Matakuliah(
            kode_mk='IF3140',
            nama_mk='Pengembangan Aplikasi Web',
            sks=3,
            semester=5,
        ),
        models.Matakuliah(
            kode_mk='IF3150',
            nama_mk='Basis Data',
            sks=3,
            semester=4,
        ),
    ]

    for mk in daftar_matakuliah:
        if not dbsession.query(models.Matakuliah).filter_by(kode_mk=mk.kode_mk).first():
            dbsession.add(mk)

def parse_args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        'config_uri',
        help='Configuration file, e.g., development.ini',
    )
    return parser.parse_args(argv[1:])

def main(argv=sys.argv):
    args = parse_args(argv)
    setup_logging(args.config_uri)
    env = bootstrap(args.config_uri)

    try:
        with env['request'].tm:
            dbsession = env['request'].dbsession
            setup_models(dbsession)
            print('Berhasil memasukkan data seeding awal mahasiswa dan matakuliah.')
    except OperationalError:
        print('Pyramid gagal terhubung ke database PostgreSQL.')

if __name__ == '__main__':
    main()