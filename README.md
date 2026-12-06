# Albion Noel Gift Shop

Toko online hadiah Natal bergaya klasik Inggris yang terintegrasi dengan model AI
**K-Means Clustering** untuk segmentasi pelanggan berbasis **RFM** (Recency, Frequency, Monetary).

UAS Mata Kuliah **Pemrograman Web Framework (Python) - TIH07**,
Program Studi Informatika, Fakultas Teknologi dan Desain, Universitas Bunda Mulia Ancol (2026).

| Anggota | NIM | Peran |
|---|---|---|
| Joshua Yovany Karnadi | 32240118 | Preprocessing & feature engineering RFM, training & evaluasi K-Means, halaman Contact Us, laporan |
| Jovan Sebastian | 32240206 | Pengembangan website (FastAPI, Jinja2, CSS, JS), integrasi PostgreSQL & CRUD prediksi, profil segmen |

**Stack:** FastAPI (`<0.130.0`), Jinja2, HTML/CSS/JavaScript, PostgreSQL + SQLAlchemy 2.x, scikit-learn.

## Status pengerjaan

| Tahap | Isi | Status |
|---|---|---|
| 1 | Struktur folder, `requirements.txt`, `database.py`, `models.py`, seeder, `ai_service.py`, `train_model.py`, README | Selesai |
| 2 | `app/main.py` + routers (Auth, Shop/Cart/Orders, Admin Products, Admin Segmentasi) | Menunggu |
| 3 | `style.css` + seluruh template Jinja2 | Menunggu |

## Struktur folder

```
albion-noel-gift-shop/
├── app/
│   ├── __init__.py
│   ├── main.py                 (Tahap 2)
│   ├── database.py             engine, session, init_db, auto-create database
│   ├── models.py               User, Product, Order, OrderItem, SegmentasiHasil
│   ├── security.py             hashing password (PBKDF2-SHA256)
│   ├── seed.py                 seeder akun demo, 10 produk, order demo
│   ├── ai_service.py           load model, predict_segment, hitung RFM dari order
│   ├── routers/                (Tahap 2: auth, customer, admin_products, admin_segmentasi)
│   ├── templates/              (Tahap 3)
│   └── static/
│       ├── css/                (Tahap 3: style.css)
│       ├── js/
│       └── img/
│           ├── products/       ikon SVG produk (sudah ada)
│           ├── elbow.png       dibuat oleh train_model.py
│           └── cluster.png     dibuat oleh train_model.py
├── data/                       taruh dataset Online Retail II (.xlsx / .csv) di sini
├── model/                      segmentasi_model.joblib & model_info.json (hasil train_model.py)
├── train_model.py
├── requirements.txt
├── .env.example
└── README.md
```

## Cara menjalankan (setelah Tahap 2 & 3 selesai)

1. **Virtual environment & dependensi**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows  (Linux/Mac: source .venv/bin/activate)
   pip install -r requirements.txt
   ```
2. **PostgreSQL**: pastikan server berjalan di `localhost:5432` dengan user `postgres` / password `postgres`.
   Database `albion_noel_db` dibuat otomatis saat aplikasi start. URL bisa diganti lewat variabel
   lingkungan `DATABASE_URL` (lihat `.env.example`).
3. **Latih model AI** (wajib sebelum fitur segmentasi dipakai):
   - Unduh dataset **Online Retail II** (UCI) dan taruh di folder `data/`.
   - Jalankan `python train_model.py`. Hasilnya: `model/segmentasi_model.joblib`,
     `model/model_info.json`, `app/static/img/elbow.png`, `app/static/img/cluster.png`.
4. **Jalankan aplikasi** (Tahap 2): `uvicorn app.main:app --reload` lalu buka http://127.0.0.1:8000

Seeder berjalan otomatis saat startup (idempoten, aman dijalankan berulang). Bisa juga manual:
`python -m app.seed`.

## Akun demo

| Role | Email | Password |
|---|---|---|
| Admin | `admin@albionnoel.com` | `admin123` |
| Customer | `joshua@example.com` | `user123` |
| Customer | `jovan@example.com` | `user123` |

## Catatan desain

- **Prediksi runtime:** `np.log1p([[R, F, M]])` -> `scaler.transform` -> `kmeans.predict` ->
  `cluster_labels[cluster]` dan `strategi[segmen]` (lihat `app/ai_service.py`).
- **Mode 1 segmentasi (pelanggan toko):** Recency = selisih hari dari order terakhir (minimal 1,
  mengikuti snapshot = tanggal terakhir + 1 hari pada `train_model.py`), Frequency = jumlah order,
  Monetary = total belanja GBP.
- **Order demo:** seeder membuat beberapa order untuk Joshua dan Jovan agar Mode 1 langsung bisa dicoba.
- **Keranjang** disimpan di session (cookie), bukan tabel; tabel `orders` dibuat saat checkout.
- `order_items` menyimpan snapshot nama & harga produk, dan `product_id` bernilai NULL bila produk
  dihapus admin, sehingga riwayat pesanan tetap utuh.
- Nilai metrik pada Home (Silhouette 0.3653, Davies-Bouldin 0.9303, Calinski-Harabasz 5061.72) dibaca dari
  `model_info.json`; jika file belum ada, dipakai nilai fallback dari spesifikasi.
