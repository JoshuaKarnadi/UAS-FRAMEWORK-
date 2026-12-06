# YUBIEM Gift Shop

Toko online hadiah Natal bergaya klasik Inggris (*British Heritage Boutique*) yang terintegrasi dengan model AI **K-Means Clustering** untuk segmentasi pelanggan berbasis **RFM** (*Recency, Frequency, Monetary*).

UAS Mata Kuliah **Pemrograman Web Framework (Python) - TIH07**,  
Program Studi Informatika, Fakultas Teknologi dan Desain, Universitas Bunda Mulia Ancol (2026).

| Anggota | NIM | Peran |
|---|---|---|
| Joshua Yovany Karnadi | 32240118 | Preprocessing & feature engineering RFM, training & evaluasi K-Means, halaman Contact Us, laporan |
| Jovan Sebastian | 32240206 | Pengembangan website (FastAPI, Jinja2, CSS, JS), integrasi PostgreSQL & CRUD prediksi, profil segmen |

**Stack:** FastAPI (`<0.130.0`), Jinja2, HTML/CSS/JavaScript, PostgreSQL (`psycopg[binary]`) + SQLAlchemy 2.x, scikit-learn.

## Status Pengerjaan

| Tahap | Isi | Status |
|---|---|---|
| 1 | Struktur folder, `requirements.txt`, `database.py`, `models.py`, `seed.py`, `ai_service.py`, `train_model.py` | Selesai |
| 2 | `app/main.py` + seluruh routers (`public`, `auth`, `customer`, `admin_dashboard`, `admin_products`, `admin_segmentasi`) | Selesai |
| 3 | Desain editorial `style.css`, `app.js`, 11 template Jinja2, dan ilustrasi produk Natal | Selesai |

## Struktur Folder

```text
yubiem-gift-shop/
├── app/
│   ├── __init__.py
│   ├── main.py                 Entry point FastAPI, mounting static & routers
│   ├── config.py               Konfigurasi toko (YUBIEM Gift Shop) & secret key
│   ├── database.py             Engine, session, init_db, auto-create database yubiem_db
│   ├── models.py               User, Product, Order, OrderItem, SegmentasiHasil
│   ├── security.py             Hashing & verifikasi password (PBKDF2-SHA256)
│   ├── seed.py                 Seeder akun demo, 10 produk Natal, dan order demo
│   ├── ai_service.py           Load model K-Means, predict_segment, hitung RFM dari order
│   ├── deps.py                 Dependency session, proteksi role, helper render & filter Jinja2
│   ├── utils.py                Helper format mata uang GBP & tanggal Indonesia
│   ├── routers/
│   │   ├── public.py           Beranda (/) & Contact Us (/contact)
│   │   ├── auth.py             Login, Register, Logout
│   │   ├── customer.py         Katalog (/shop), Keranjang (/cart), Pesanan (/my-orders)
│   │   ├── admin_dashboard.py  Ringkasan & update status pesanan (/admin)
│   │   ├── admin_products.py   CRUD produk hadiah (/admin/products)
│   │   └── admin_segmentasi.py Segmentasi AI Mode 1 & Mode 2 + CRUD riwayat (/admin/segmentasi)
│   ├── templates/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── contact.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── shop.html
│   │   ├── cart.html
│   │   ├── my_orders.html
│   │   ├── admin_dashboard.html
│   │   ├── admin_products.html
│   │   └── admin_segmentasi.html
│   └── static/
│       ├── css/
│       │   └── style.css       Desain British Heritage Editorial
│       ├── js/
│       │   └── app.js          Interaktivitas keranjang, filter, & konfirmasi aksi
│       └── img/
│           ├── products/       11 ilustrasi produk hadiah Natal
│           ├── elbow.png       Grafik Elbow Method (dibuat oleh train_model.py)
│           └── cluster.png     Visualisasi 4 cluster RFM (dibuat oleh train_model.py)
├── data/                       Dataset Online Retail II (.xlsx / .csv)
├── model/                      segmentasi_model.joblib & model_info.json (hasil train_model.py)
├── train_model.py              Script preprocessing RFM & training K-Means (k=4)
├── requirements.txt
├── .env.example
└── README.md
```

## Cara Menjalankan

1. **Virtual environment & dependensi**
   ```bash
   python -m venv venv
   venv\Scripts\activate            # Windows (Linux/Mac: source venv/bin/activate)
   pip install -r requirements.txt
   ```
   *(Pastikan paket `psycopg[binary]` sudah terpasang jika menggunakan driver `postgresql+psycopg://`).*

2. **PostgreSQL**
   - Pastikan layanan PostgreSQL berjalan di `localhost:5432` dengan kredensial yang sesuai di `.env` (atau `app/database.py`).
   - Database **`yubiem_db`** beserta seluruh tabel akan dibuat secara otomatis saat aplikasi dijalankan pertama kali.

3. **Latih model AI** *(jika file di folder `model/` belum tersedia)*
   - Unduh dataset **Online Retail II** (UCI Machine Learning Repository) dan letakkan di folder `data/`.
   - Jalankan:
     ```bash
     python train_model.py
     ```
   - Output yang dihasilkan: `model/segmentasi_model.joblib`, `model/model_info.json`, `app/static/img/elbow.png`, dan `app/static/img/cluster.png`.

4. **Jalankan server aplikasi**
   ```bash
   uvicorn app.main:app --reload
   ```
   Buka browser dan akses **`http://127.0.0.1:8000`** (atau dokumentasi interaktif API di **`http://127.0.0.1:8000/docs`**).

Seeder berjalan otomatis saat startup (idempoten, aman dijalankan berulang).

## Akun Demo

| Role | Email | Password |
|---|---|---|
| Admin | `admin@albionnoel.com` | `admin123` |
| Customer | `joshua@example.com` | `user123` |
| Customer | `jovan@example.com` | `user123` |

*(Catatan: Jika Anda mengubah email admin pada `app/seed.py`, gunakan kredensial yang telah disesuaikan).*

## Catatan Desain & Arsitektur

- **Prediksi Runtime:** Input $[R, F, M]$ ditransformasi menggunakan $\log(1 + x)$ (`np.log1p([[R, F, M]])`) $\rightarrow$ `scaler.transform` $\rightarrow$ `kmeans.predict` $\rightarrow$ pemetaan ke label segmen dan rekomendasi strategi pemasaran (lihat `app/ai_service.py`).
- **Mode 1 Segmentasi (Pelanggan Toko):** Menghitung nilai RFM langsung dari transaksi database PostgreSQL:
  - **Recency ($R$):** Selisih hari sejak pesanan terakhir (minimal $1$ hari).
  - **Frequency ($F$):** Total jumlah pesanan yang dibuat pelanggan.
  - **Monetary ($M$):** Total akumulasi belanja dalam mata uang GBP ($\pounds$).
- **Mode 2 Segmentasi (Simulasi Manual):** Admin dapat memasukkan angka $R, F, M$ secara bebas untuk menguji hasil pengelompokan model tanpa terikat akun pelanggan.
- **Keranjang & Pesanan:** Keranjang belanja disimpan berbasis *session* (cookie), sedangkan pencatatan ke tabel `orders` dan `order_items` dilakukan saat checkout.
- **Integritas Riwayat Transaksi:** `order_items` menyimpan *snapshot* nama dan harga produk saat transaksi terjadi, sehingga riwayat pesanan tetap aman meskipun produk dihapus oleh admin.
- **Metrik Evaluasi Model:** Nilai *Silhouette Score*, *Davies-Bouldin Index*, dan *Calinski-Harabasz Index* pada halaman Beranda dibaca dinamis dari `model/model_info.json`.