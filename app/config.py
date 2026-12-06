"""Konfigurasi umum aplikasi YUBIEM Gift Shop."""
import os

NAMA_TOKO = "YUBIEM Gift Shop"
TAGLINE = "Hadiah Natal klasik Inggris, dipilih dengan hati"
SECRET_KEY = os.getenv("SECRET_KEY", "yubiem-dev-secret-ganti-di-produksi")
SESSION_MAX_AGE = 60 * 60 * 24 * 7  # 7 hari

MATA_KULIAH = "Pemrograman Web Framework (Python) - TIH07"
INSTITUSI = {
    "prodi": "Program Studi Informatika",
    "kelas": "5PIF3",
    "fakultas": "Fakultas Teknologi dan Desain",
    "universitas": "Universitas Bunda Mulia Ancol",
    "tahun": 2026,
}

DEFAULT_IMAGE = "/static/img/products/default.svg"
KATEGORI_DEFAULT = ["Makanan & Manisan", "Minuman", "Dekorasi & Pesta", "Fashion", "Hamper"]
