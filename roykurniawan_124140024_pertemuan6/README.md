# Praktikum Pertemuan 6 — RESTful API Mahasiswa dan Matakuliah (Pyramid Framework)

- **Nama Lengkap:** Roy Kurniawan
- **NIM:** 124140024
- **Kelas Praktikum:** RA

## Deskripsi Aplikasi

Aplikasi backend RESTful API yang dibangun menggunakan **Pyramid Framework**, **SQLAlchemy**, **Alembic**, dan **PostgreSQL** untuk mengelola data **Mahasiswa** dan **Matakuliah**. Aplikasi ini mendukung operasi CRUD penuh, pengelolaan skema basis data melalui dua file migrasi Alembic terpisah, pengisian data awal (*seeding*), validasi input (termasuk pengecekan tipe integer positif untuk `sks` dan `semester`), serta respons status HTTP `200 OK`, `400 Bad Request`, dan `404 Not Found`.

## Struktur Proyek

```text
roykurniawan_124140024_pertemuan6/
├── .gitignore
├── development.ini
├── production.ini
├── setup.py
├── README.md
├── screenshots/
│   ├── mahasiswa_get.png
│   ├── mahasiswa_crud.png
│   ├── matakuliah_get.png
│   ├── matakuliah_crud.png
│   └── validasi_error.png
└── pyramid_mahasiswa/
    ├── __init__.py
    ├── routes.py
    ├── alembic/
    │   ├── env.py
    │   └── versions/
    │       ├── 20261122_cbdc7359ec45.py
    │       └── 20261122_0f4676c5a0f0.py
    ├── models/
    │   ├── __init__.py
    │   ├── meta.py
    │   ├── mahasiswa.py
    │   └── matakuliah.py
    ├── scripts/
    │   ├── __init__.py
    │   └── initialize_db.py
    └── views/
        ├── __init__.py
        ├── default.py
        ├── mahasiswa.py
        └── matakuliah.py
```

## Instalasi, Migrasi, dan Menjalankan Server

1. **Buat dan aktifkan virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. **Pasang paket proyek dan driver PostgreSQL**
   ```bash
   python -m pip install -e ".[testing]"
   python -m pip install pg8000
   ```

3. **Buat database dan user di PostgreSQL**
   Masuk ke `psql -U postgres`, lalu jalankan:
   ```sql
   CREATE DATABASE pyramid_mahasiswa;
   CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
   GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;
   \c pyramid_mahasiswa
   GRANT ALL ON SCHEMA public TO pyramid_user;
   ```
   Konfigurasi koneksi pada `development.ini`:
   ```ini
   sqlalchemy.url = postgresql+pg8000://pyramid_user:pyramid_pass@localhost:5432/pyramid_mahasiswa
   ```

4. **Jalankan migrasi Alembic dan seeding data awal**
   ```bash
   alembic -c development.ini upgrade head
   python -m pyramid_mahasiswa.scripts.initialize_db development.ini
   ```

5. **Jalankan server pengembangan**
   ```bash
   pserve development.ini --reload
   ```
   Server berjalan pada `http://localhost:6543`.

## Daftar Endpoint API

### Mahasiswa

| Method | Endpoint | Fungsi |
| :--- | :--- | :--- |
| `GET` | `/api/mahasiswa` | Menampilkan seluruh data mahasiswa |
| `GET` | `/api/mahasiswa/{id}` | Menampilkan detail mahasiswa berdasarkan ID |
| `POST` | `/api/mahasiswa` | Menambahkan data mahasiswa baru |
| `PUT` | `/api/mahasiswa/{id}` | Memperbarui data mahasiswa berdasarkan ID |
| `DELETE` | `/api/mahasiswa/{id}` | Menghapus data mahasiswa berdasarkan ID |

### Matakuliah

| Method | Endpoint | Fungsi |
| :--- | :--- | :--- |
| `GET` | `/api/matakuliah` | Menampilkan seluruh data matakuliah |
| `GET` | `/api/matakuliah/{id}` | Menampilkan detail matakuliah berdasarkan ID |
| `POST` | `/api/matakuliah` | Menambahkan data matakuliah baru (`sks` dan `semester` wajib integer > 0) |
| `PUT` | `/api/matakuliah/{id}` | Memperbarui data matakuliah berdasarkan ID |
| `DELETE` | `/api/matakuliah/{id}` | Menghapus data matakuliah berdasarkan ID |

## Bukti Pengujian API (`curl`)

### 1. GET Mahasiswa (List & Detail)
![GET Mahasiswa](./screenshots/mahasiswa_get.png)

### 2. POST, PUT, dan DELETE Mahasiswa
![CRUD Mahasiswa](./screenshots/mahasiswa_crud.png)

### 3. GET Matakuliah (List & Detail)
![GET Matakuliah](./screenshots/matakuliah_get.png)

### 4. POST, PUT, dan DELETE Matakuliah
![CRUD Matakuliah](./screenshots/matakuliah_crud.png)

### 5. Pengujian Validasi (`400 Bad Request`) dan Data Tidak Ditemukan (`404 Not Found`)
![Validasi Error](./screenshots/validasi_error.png)