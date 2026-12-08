# CBIR Gambar — Praktikum Database Multimedia

Aplikasi pencarian gambar berbasis warna (CBIR) dengan Laravel dan Python.

## Isi Repository
- **laravel-cbir**: aplikasi web Laravel (CRUD gambar, reindex fitur, pencarian gambar), termasuk database `SQL_db_cbir.sql`.
- **python-cbir**: server Flask untuk ekstraksi fitur gambar (histogram warna HSV, 512 fitur).

## Cara Menjalankan
1. Nyalakan MySQL di XAMPP, buat database, lalu import `laravel-cbir/SQL_db_cbir.sql`.
2. Jalankan Python:
   ```
   cd python-cbir
   pip install -r requirements.txt
   python app.py
   ```
3. Jalankan Laravel:
   ```
   cd laravel-cbir
   composer install
   copy .env.example .env
   php artisan key:generate
   php artisan storage:link
   php artisan serve
   ```
4. Buka http://127.0.0.1:8000