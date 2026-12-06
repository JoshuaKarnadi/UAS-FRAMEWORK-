"""Halaman publik: Home (/) dan Contact Us (/contact)."""
import json
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import config
from ..ai_service import get_model_info, get_profil_segmen, grafik_tersedia, model_tersedia
from ..database import get_db
from ..deps import BASE_DIR, current_user_optional, flash, render
from ..models import Product, User, utcnow
from ..utils import EMAIL_RE

router = APIRouter(tags=["public"])

PESAN_FILE = BASE_DIR.parent / "data" / "pesan_kontak.jsonl"

ANGGOTA = [
    {
        "nama": "Joshua Yovany Karnadi",
        "nim": "32240118",
        "inisial": "JK",
        "peran": "Data & AI",
        "tugas": [
            "Preprocessing Data & Feature Engineering (RFM)",
            "Training & Evaluasi Model AI (K-Means Clustering)",
            "Halaman Contact Us",
            "Penyusunan Laporan",
        ],
    },
    {
        "nama": "Jovan Sebastian",
        "nim": "32240206",
        "inisial": "JS",
        "peran": "Web & Database",
        "tugas": [
            "Pengembangan Website (FastAPI, Jinja2, CSS, JS)",
            "Integrasi Database (PostgreSQL) & Fitur CRUD Prediksi",
            "Penyusunan Profil Segmen",
        ],
    },
]


@router.get("/")
def home(request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(current_user_optional)):
    """Template home.html -> context:
    produk_unggulan (list[Product]), total_produk (int),
    info (dict: dataset, model, metrics, elbow, clusters; sudah ada fallback),
    profil_segmen (list[dict: segmen, badge, strategi, statistik|None]),
    grafik (dict: elbow bool, cluster bool), model_tersedia (bool)"""
    unggulan = list(db.scalars(
        select(Product).where(Product.stok > 0).order_by(Product.harga_gbp.desc()).limit(4)
    ))
    ctx = {
        "produk_unggulan": unggulan,
        "total_produk": db.scalar(select(func.count(Product.id))) or 0,
        "info": get_model_info(),
        "profil_segmen": get_profil_segmen(),
        "grafik": grafik_tersedia(),
        "model_tersedia": model_tersedia(),
    }
    return render(request, "home.html", ctx, user)


def _ctx_contact(form: Optional[dict] = None, error: Optional[str] = None) -> dict:
    return {
        "anggota": ANGGOTA,
        "matkul": config.MATA_KULIAH,
        "institusi": config.INSTITUSI,
        "form": form or {"nama": "", "email": "", "pesan": ""},
        "error": error,
    }


@router.get("/contact")
def contact_page(request: Request, user: Optional[User] = Depends(current_user_optional)):
    """Template contact.html -> context: anggota (list[dict nama,nim,inisial,peran,tugas[]]),
    matkul (str), institusi (dict prodi,kelas,fakultas,universitas,tahun),
    form (dict nama,email,pesan), error (str|None)"""
    return render(request, "contact.html", _ctx_contact(), user)


@router.post("/contact")
def contact_submit(
    request: Request,
    nama: str = Form(""),
    email: str = Form(""),
    pesan: str = Form(""),
    user: Optional[User] = Depends(current_user_optional),
):
    nama, email, pesan = " ".join(nama.split()), email.strip(), pesan.strip()
    form = {"nama": nama, "email": email, "pesan": pesan}

    error = None
    if len(nama) < 2 or len(nama) > 100:
        error = "Nama wajib diisi (2-100 karakter)."
    elif len(email) > 150 or not EMAIL_RE.match(email):
        error = "Format email tidak valid."
    elif len(pesan) < 5 or len(pesan) > 1000:
        error = "Pesan wajib diisi (5-1000 karakter)."
    if error:
        return render(request, "contact.html", _ctx_contact(form, error), user, status_code=400)

    # Pesan disimpan sebagai baris JSON (tidak ada tabel khusus pada spesifikasi)
    PESAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with PESAN_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"waktu": utcnow().isoformat(timespec="seconds"), **form}, ensure_ascii=False) + "\n")
    flash(request, "Terima kasih! Pesan Anda sudah kami terima.")
    return RedirectResponse("/contact", status_code=303)
