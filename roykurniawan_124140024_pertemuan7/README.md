# Tugas Pertemuan 7 - Library REST API

Nama: Roy Kurniawan  
NIM: 124140024  
Kelas: RA  
Mata Kuliah: Pengembangan Aplikasi Web

## Deskripsi

Backend REST API untuk mengelola data penulis (Author) dan buku (Book) menggunakan Pyramid, SQLAlchemy, Alembic, Marshmallow, dan PostgreSQL. Kode dipisahkan ke dalam `models`, `schemas`, `services`, dan `views` sesuai struktur pada modul Pertemuan 7.

## Relasi Model

Aplikasi ini punya 2 model dengan relasi One-to-Many (satu author bisa memiliki banyak buku):

- `Author` (tabel `authors`): berisi `id`, `name`, `email` (unique), `bio`, `created_at`, dan `updated_at`.
- `Book` (tabel `books`): berisi `id`, `title`, `isbn` (unique), `published_year`, `stock`, `author_id`, `created_at`, dan `updated_at`.

Kolom `author_id` pada tabel `books` menjadi foreign key ke `authors.id` dengan `ondelete='CASCADE'`. Di SQLAlchemy, relasi dihubungkan lewat `relationship` dengan `back_populates` dan `cascade='all, delete-orphan'`, sehingga ketika satu author dihapus, buku yang terhubung dengannya ikut terhapus.

## Daftar Endpoint

- `GET /` : cek status API dan daftar endpoint
- `GET /api/authors` : ambil semua data author (bisa filter pakai `?search=`)
- `POST /api/authors` : tambah author baru
- `GET /api/authors/{id}` : detail author beserta daftar bukunya
- `PUT /api/authors/{id}` : ubah data author
- `DELETE /api/authors/{id}` : hapus author
- `GET /api/authors/{id}/books` : ambil daftar buku milik author tertentu
- `GET /api/books` : ambil semua data buku (bisa filter pakai `?search=` dan `?author_id=`)
- `POST /api/books` : tambah buku baru
- `GET /api/books/{id}` : detail buku beserta data author
- `PUT /api/books/{id}` : ubah data buku
- `DELETE /api/books/{id}` : hapus buku

## Instalasi dan Konfigurasi

1. Buat dan aktifkan virtual environment di folder `roykurniawan_124140024_pertemuan7`:

```bash
python -m venv venv
source venv/Scripts/activate
```

2. Masuk ke folder `library_api` lalu install dependensi proyek:

```bash
cd library_api
pip install -e ".[testing]"
```

3. Buat database PostgreSQL bernama `library_api_db`, lalu buat file `.env` di dalam `library_api/` menyesuaikan konfigurasi PostgreSQL lokal:

```env
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=library_api_db
```

## Migrasi Database (Alembic)

Jalankan perintah berikut dari dalam folder `library_api/` untuk menerapkan tabel ke PostgreSQL:

```bash
alembic -c development.ini upgrade head
```

Jika ingin sekalian mengisi data awal (1 author dan 1 buku), jalankan:

```bash
python -m library_api.scripts.initialize_db development.ini
```

## Menjalankan Server

Pastikan virtual environment aktif dan berada di folder `library_api/`:

```bash
pserve development.ini --reload
```

Server dapat diakses melalui `http://localhost:6543/`.

## Menjalankan Unit Test

Pengujian ditulis menggunakan `pytest` pada `tests/test_views.py` dan `tests/test_functional.py` yang mencakup endpoint utama, 404, serta alur CRUD dan validasi untuk Author dan Book:

```bash
pytest -v
```