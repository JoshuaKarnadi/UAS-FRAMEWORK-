"""Layanan AI: memuat model K-Means (RFM) dan memprediksi segmen pelanggan.

Artefak dihasilkan oleh `train_model.py`:
  - model/segmentasi_model.joblib  -> {"scaler", "kmeans", "cluster_labels", "strategi"}
  - model/model_info.json          -> metadata dataset, metrik, profil cluster
"""
import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Optional

import joblib
import numpy as np
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Order, User, ROLE_CUSTOMER, SegmentasiHasil, utcnow

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "model" / "segmentasi_model.joblib"
INFO_PATH = BASE_DIR / "model" / "model_info.json"

SEGMEN_URUTAN = ["Champions", "Loyal", "Berpotensi", "Hampir Hilang"]

# Fallback rekomendasi (identik dengan STRATEGI di train_model.py) bila model belum dilatih
STRATEGI_DEFAULT = {
    "Champions": "Pelanggan terbaik: baru belanja, sering, dan nilainya besar. "
                 "Beri reward eksklusif, akses produk lebih awal, dan program referral.",
    "Loyal": "Pelanggan setia yang rutin belanja. Tawarkan program "
             "poin/membership, bundling, dan upsell produk bernilai lebih tinggi.",
    "Berpotensi": "Pelanggan dengan potensi tumbuh. Kirim rekomendasi produk "
                  "personal, diskon terbatas, dan dorong belanja ulang.",
    "Hampir Hilang": "Sudah lama tidak belanja dan jarang bertransaksi. Jalankan "
                     "kampanye win-back: voucher comeback dan survei alasan berhenti.",
}

# Kelas CSS badge per segmen (didefinisikan di style.css pada Tahap 3)
SEGMEN_BADGE = {
    "Champions": "badge-champions",
    "Loyal": "badge-loyal",
    "Berpotensi": "badge-berpotensi",
    "Hampir Hilang": "badge-hilang",
}

# Fallback informasi dataset & metrik jika model_info.json belum ada
DEFAULT_INFO = {
    "dataset": {
        "nama": "Online Retail II (UCI Machine Learning Repository)",
        "baris_mentah": 1067371,
        "baris_bersih": 805549,
        "jumlah_pelanggan": 5878,
        "negara": 41,
        "tanggal_awal": "2009-12-01",
        "tanggal_akhir": "2011-12-09",
        "atribut": ["Invoice", "Stock Code", "Description", "Quantity",
                    "InvoiceDate", "Price", "Customer ID", "Country"],
    },
    "model": {
        "algoritma": "K-Means",
        "k": 4,
        "fitur": ["Recency", "Frequency", "Monetary"],
        "preprocessing": "log1p + StandardScaler",
    },
    "metrics": {
        "silhouette_score": 0.3653,
        "davies_bouldin_index": 0.9303,
        "calinski_harabasz": 5061.72,
    },
    "elbow": [],
    "clusters": [],
}


class ModelNotFoundError(RuntimeError):
    """Model belum dilatih / file .joblib tidak ditemukan."""


def model_tersedia() -> bool:
    return MODEL_PATH.exists()


@lru_cache(maxsize=1)
def load_model() -> dict:
    if not MODEL_PATH.exists():
        raise ModelNotFoundError(
            "File model/segmentasi_model.joblib belum ada. Taruh dataset Online Retail II "
            "di folder data/ lalu jalankan: python train_model.py"
        )
    bundle = joblib.load(MODEL_PATH)
    for key in ("scaler", "kmeans", "cluster_labels", "strategi"):
        if key not in bundle:
            raise ModelNotFoundError(f"Artefak model tidak lengkap (kunci '{key}' hilang).")
    return bundle


@lru_cache(maxsize=1)
def _load_info_file() -> dict:
    if not INFO_PATH.exists():
        return {}
    try:
        return json.loads(INFO_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def get_model_info() -> dict:
    """Metadata untuk halaman Home: nilai dari model_info.json, fallback ke DEFAULT_INFO."""
    info = _load_info_file()
    hasil = {}
    for key, default in DEFAULT_INFO.items():
        nilai = info.get(key)
        if isinstance(default, dict):
            gabung = dict(default)
            if isinstance(nilai, dict):
                gabung.update({k: v for k, v in nilai.items() if v is not None})
            hasil[key] = gabung
        else:
            hasil[key] = nilai if nilai else default
    return hasil


def reload_model() -> None:
    """Kosongkan cache (dipakai setelah train_model.py dijalankan ulang)."""
    load_model.cache_clear()
    _load_info_file.cache_clear()


def _angka_valid(nilai, nama: str) -> float:
    try:
        x = float(nilai)
    except (TypeError, ValueError):
        raise ValueError(f"{nama} harus berupa angka.")
    if math.isnan(x) or math.isinf(x) or x < 0:
        raise ValueError(f"{nama} tidak boleh negatif.")
    return x


def predict_segment(recency, frequency, monetary) -> dict:
    """Prediksi segmen: log1p -> scaler.transform -> kmeans.predict -> label & strategi."""
    r = _angka_valid(recency, "Recency")
    f = _angka_valid(frequency, "Frequency")
    m = _angka_valid(monetary, "Monetary")

    bundle = load_model()
    x_log = np.log1p(np.array([[r, f, m]]))
    x_scaled = bundle["scaler"].transform(x_log)
    cluster = int(bundle["kmeans"].predict(x_scaled)[0])

    segmen = bundle["cluster_labels"][cluster]
    rekomendasi = bundle["strategi"][segmen]
    return {
        "recency": int(round(r)),
        "frequency": int(round(f)),
        "monetary": round(m, 2),
        "cluster": cluster,
        "segmen": segmen,
        "strategi": rekomendasi,
    }


def badge_class(segmen: str) -> str:
    return SEGMEN_BADGE.get(segmen, "badge-default")


# ---------------------------------------------------------------------------
# Helper RFM dari transaksi toko (Mode 1 halaman Segmentasi AI)
# ---------------------------------------------------------------------------
def hitung_rfm_user(db: Session, user_id: int) -> Optional[dict]:
    """Hitung RFM seorang customer dari tabel orders; None jika belum pernah belanja.

    Recency  = selisih hari dari order terakhir sampai sekarang (minimal 1, sama seperti
               train_model.py yang memakai snapshot = tanggal terakhir + 1 hari)
    Frequency= jumlah order
    Monetary = total belanja dalam GBP
    """
    terakhir, jumlah, total = db.execute(
        select(func.max(Order.created_at), func.count(Order.id), func.coalesce(func.sum(Order.total_gbp), 0.0))
        .where(Order.user_id == user_id)
    ).one()
    if not jumlah:
        return None
    selisih = (utcnow().date() - terakhir.date()).days
    return {
        "recency": max(selisih, 1),
        "frequency": int(jumlah),
        "monetary": round(float(total), 2),
    }


def daftar_customer_berbelanja(db: Session) -> list:
    """Customer terdaftar yang sudah punya minimal satu order."""
    return list(db.scalars(
        select(User).where(User.role == ROLE_CUSTOMER, User.id.in_(select(Order.user_id)))
        .order_by(User.nama)
    ))


def distribusi_segmen(db: Session) -> dict:
    """Jumlah hasil segmentasi per segmen (untuk dashboard admin), urut sesuai SEGMEN_URUTAN."""
    baris = dict(db.execute(
        select(SegmentasiHasil.segmen, func.count(SegmentasiHasil.id)).group_by(SegmentasiHasil.segmen)
    ).all())
    return {s: int(baris.get(s, 0)) for s in SEGMEN_URUTAN}


# ---------------------------------------------------------------------------
# Helper untuk halaman Home
# ---------------------------------------------------------------------------
def get_strategi() -> dict:
    """Strategi per segmen: dari model bila tersedia, jika tidak dari STRATEGI_DEFAULT."""
    if model_tersedia():
        try:
            return load_model()["strategi"]
        except Exception:
            pass
    return STRATEGI_DEFAULT


def get_profil_segmen() -> list:
    """Profil 4 segmen (urut SEGMEN_URUTAN) untuk Home: strategi + statistik median cluster."""
    clusters = get_model_info().get("clusters") or []
    per_segmen = {c["segmen"]: c for c in clusters if isinstance(c, dict) and "segmen" in c}
    strategi = get_strategi()
    return [
        {
            "segmen": s,
            "badge": badge_class(s),
            "strategi": strategi.get(s, ""),
            "statistik": per_segmen.get(s),  # {cluster, jumlah, recency, frequency, monetary} / None
        }
        for s in SEGMEN_URUTAN
    ]


def grafik_tersedia() -> dict:
    img = BASE_DIR / "app" / "static" / "img"
    return {"elbow": (img / "elbow.png").exists(), "cluster": (img / "cluster.png").exists()}
