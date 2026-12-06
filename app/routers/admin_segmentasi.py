"""Halaman Prediksi & Segmentasi Pelanggan AI untuk admin (/admin/segmentasi): Create, Read, Delete."""
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import ai_service
from ..database import get_db
from ..deps import admin_required, flash, render
from ..models import SUMBER_MANUAL, SUMBER_TOKO, SegmentasiHasil, User
from ..utils import parse_float, parse_int

router = APIRouter(prefix="/admin/segmentasi", tags=["admin-segmentasi"])


def _redirect() -> RedirectResponse:
    return RedirectResponse("/admin/segmentasi", status_code=303)


def _simpan(db: Session, nama: str, sumber: str, user_id: Optional[int], hasil: dict) -> SegmentasiHasil:
    baris = SegmentasiHasil(
        nama_pelanggan=nama,
        sumber_data=sumber,
        user_id=user_id,
        recency=hasil["recency"],
        frequency=hasil["frequency"],
        monetary=hasil["monetary"],
        cluster=hasil["cluster"],
        segmen=hasil["segmen"],
        strategi=hasil["strategi"],
    )
    db.add(baris)
    db.commit()
    return baris


def _render_halaman(
    request: Request,
    db: Session,
    user: User,
    form_data: Optional[dict] = None,
    error: Optional[str] = None,
    status_code: int = 200,
):
    """Template admin_segmentasi.html -> context:
    model_tersedia (bool),
    customers (list[dict: user (User), rfm (dict recency, frequency, monetary)]) - Mode 1,
    hasil (list[SegmentasiHasil], terbaru dulu; kolom: id, nama_pelanggan, sumber_data, user_id,
           recency, frequency, monetary, cluster, segmen, strategi, created_at),
    distribusi (dict segmen -> jumlah), segmen_urutan (list[str]),
    form_data (dict nama_pelanggan, recency, frequency, monetary | None) - Mode 2 saat error,
    error (str|None, error Mode 2),
    sumber_toko / sumber_manual (str label sumber_data)"""
    customers = []
    for c in ai_service.daftar_customer_berbelanja(db):
        rfm = ai_service.hitung_rfm_user(db, c.id)
        if rfm:
            customers.append({"user": c, "rfm": rfm})
    hasil = list(db.scalars(
        select(SegmentasiHasil).order_by(SegmentasiHasil.created_at.desc(), SegmentasiHasil.id.desc())
    ))
    ctx = {
        "model_tersedia": ai_service.model_tersedia(),
        "customers": customers,
        "hasil": hasil,
        "distribusi": ai_service.distribusi_segmen(db),
        "segmen_urutan": ai_service.SEGMEN_URUTAN,
        "form_data": form_data,
        "error": error,
        "sumber_toko": SUMBER_TOKO,
        "sumber_manual": SUMBER_MANUAL,
    }
    return render(request, "admin_segmentasi.html", ctx, user, status_code=status_code)


@router.get("")
def segmentasi_page(request: Request, db: Session = Depends(get_db), user: User = Depends(admin_required)):
    """Read: seluruh riwayat input + hasil segmentasi + dua form Create."""
    return _render_halaman(request, db, user)


@router.post("/auto")
def segmentasi_auto(
    request: Request,
    user_id: str = Form(""),
    db: Session = Depends(get_db),
    admin: User = Depends(admin_required),
):
    """Create Mode 1: RFM dihitung otomatis dari tabel orders customer terpilih."""
    try:
        uid = parse_int(user_id, "Customer", 1)
    except ValueError:
        flash(request, "Pilih customer terlebih dahulu.", "error")
        return _redirect()

    customer = db.get(User, uid)
    if customer is None or customer.is_admin:
        flash(request, "Customer tidak ditemukan.", "error")
        return _redirect()
    rfm = ai_service.hitung_rfm_user(db, customer.id)
    if rfm is None:
        flash(request, f"{customer.nama} belum pernah berbelanja, RFM tidak dapat dihitung.", "error")
        return _redirect()

    try:
        hasil = ai_service.predict_segment(rfm["recency"], rfm["frequency"], rfm["monetary"])
    except (ai_service.ModelNotFoundError, ValueError) as e:
        flash(request, str(e), "error")
        return _redirect()

    _simpan(db, customer.nama, SUMBER_TOKO, customer.id, hasil)
    flash(request, f"Prediksi berhasil: {customer.nama} masuk segmen {hasil['segmen']}.")
    return _redirect()


@router.post("/manual")
def segmentasi_manual(
    request: Request,
    nama_pelanggan: str = Form(""),
    recency: str = Form(""),
    frequency: str = Form(""),
    monetary: str = Form(""),
    db: Session = Depends(get_db),
    admin: User = Depends(admin_required),
):
    """Create Mode 2: simulasi input RFM manual."""
    form = {"nama_pelanggan": nama_pelanggan, "recency": recency, "frequency": frequency, "monetary": monetary}
    nama = " ".join(nama_pelanggan.split())
    try:
        if len(nama) < 2 or len(nama) > 100:
            raise ValueError("Nama pelanggan wajib diisi (2-100 karakter).")
        r = parse_int(recency, "Recency", 1, 100000)
        f = parse_int(frequency, "Frequency", 1, 1000000)
        m = parse_float(monetary, "Monetary", 0.01, 100000000)
        hasil = ai_service.predict_segment(r, f, m)
    except (ai_service.ModelNotFoundError, ValueError) as e:
        return _render_halaman(request, db, admin, form, str(e), status_code=400)

    _simpan(db, nama, SUMBER_MANUAL, None, hasil)
    flash(request, f"Prediksi berhasil: {nama} masuk segmen {hasil['segmen']}.")
    return _redirect()


@router.post("/{hasil_id}/delete")
def segmentasi_delete(
    request: Request,
    hasil_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(admin_required),
):
    """Delete satu baris hasil segmentasi (konfirmasi dilakukan di front-end/JS)."""
    baris = db.get(SegmentasiHasil, hasil_id)
    if baris is None:
        flash(request, "Data tidak ditemukan.", "error")
    else:
        nama = baris.nama_pelanggan
        db.delete(baris)
        db.commit()
        flash(request, f"Data segmentasi '{nama}' dihapus.", "info")
    return _redirect()
