# Tugas Praktikum Pertemuan 6 — RESTful API Pyramid Framework

- **Nama Lengkap:** Roy Kurniawan
- **NIM:** 124140024
- **Kelas Praktikum:** RA

## Deskripsi Aplikasi

Aplikasi backend RESTful API berbasis Pyramid Framework, SQLAlchemy, Alembic, dan PostgreSQL untuk mengelola data Mahasiswa (`/api/mahasiswa`) dan Matakuliah (`/api/matakuliah`). Aplikasi ini menyediakan operasi CRUD (`GET`, `POST`, `PUT`, `DELETE`), pengelolaan skema basis data melalui migrasi Alembic, pengisian data awal (*seeding*), validasi input, serta penanganan kode status HTTP (`200 OK`, `400 Bad Request`, dan `404 Not Found`).

## Instalasi, Migrasi Database, dan Menjalankan Server

1. **Buat dan aktifkan virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. **Pasang paket aplikasi dan driver PostgreSQL**
   ```bash
   python -m pip install -e ".[testing]"
   python -m pip install pg8000
   ```

3. **Siapkan database PostgreSQL**
   Masuk ke `psql -U postgres` lalu jalankan perintah berikut:
   ```sql
   CREATE DATABASE pyramid_mahasiswa;
   CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
   GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;
   \c pyramid_mahasiswa
   GRANT ALL ON SCHEMA public TO pyramid_user;
   ```
   Pastikan baris koneksi pada `development.ini` mengarah ke database tersebut:
   ```ini
   sqlalchemy.url = postgresql+pg8000://pyramid_user:pyramid_pass@localhost:5432/pyramid_mahasiswa
   ```

4. **Jalankan migrasi Alembic dan seeding data awal**
   ```bash
   alembic -c development.ini upgrade head
   python -m pyramid_mahasiswa.scripts.initialize_db development.ini
   ```

5. **Jalankan server Pyramid**
   ```bash
   pserve development.ini --reload
   ```
   Server berjalan di `http://localhost:6543`.

## Bukti Pengujian API (`curl`)

### 1. GET Mahasiswa (Daftar & Detail)
![GET Mahasiswa](./screenshots/mahasiswa_get.png)

### 2. POST, PUT, dan DELETE Mahasiswa
![CRUD Mahasiswa](./screenshots/mahasiswa_crud.png)

### 3. GET Matakuliah (Daftar & Detail)
![GET Matakuliah](./screenshots/matakuliah_get.png)

### 4. POST, PUT, dan DELETE Matakuliah
![CRUD Matakuliah](./screenshots/matakuliah_crud.png)

### 5. Pengujian Validasi (`400 Bad Request`) dan Data Tidak Ditemukan (`404 Not Found`)
![Validasi Error](./screenshots/validasi_error.png)