"""CRUD Produk Natal untuk admin (/admin/products)."""
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import config
from ..database import get_db
from ..deps import admin_required, flash, render
from ..models import STOK_MENIPIS, Product, User
from ..utils import parse_float, parse_int

router = APIRouter(prefix="/admin/products", tags=["admin-products"])


def _validasi(nama_produk: str, kategori: str, deskripsi: str, harga_gbp: str, stok: str, image_url: str) -> dict:
    """Validasi input form produk; raise ValueError dengan pesan ramah."""
    nama_produk = " ".join(nama_produk.split())
    kategori = " ".join(kategori.split())
    deskripsi = deskripsi.strip()
    image_url = image_url.strip()

    if not nama_produk or len(nama_produk) > 150:
        raise ValueError("Nama produk wajib diisi (maks 150 karakter).")
    if not kategori or len(kategori) > 60:
        raise ValueError("Kategori wajib diisi (maks 60 karakter).")
    if len(deskripsi) > 2000:
        raise ValueError("Deskripsi maksimal 2000 karakter.")
    harga = parse_float(harga_gbp, "Harga", 0.01, 100000)
    jumlah_stok = parse_int(stok, "Stok", 0, 100000)
    if image_url:
        if len(image_url) > 500:
            raise ValueError("URL gambar maksimal 500 karakter.")
        if not image_url.startswith(("/", "http://", "https://")):
            raise ValueError("URL gambar harus diawali '/', 'http://', atau 'https://'.")
    return {
        "nama_produk": nama_produk,
        "kategori": kategori,
        "deskripsi": deskripsi,
        "harga_gbp": round(harga, 2),
        "stok": jumlah_stok,
        "image_url": image_url or config.DEFAULT_IMAGE,
    }


def _render_list(
    request: Request,
    db: Session,
    user: User,
    mode_form: Optional[str] = None,
    edit_product: Optional[Product] = None,
    form_data: Optional[dict] = None,
    error: Optional[str] = None,
    status_code: int = 200,
):
    """Template admin_products.html -> context:
    products (list[Product]; .status_stok = Tersedia/Stok Menipis/Habis), total_produk (int),
    kategori_list (list[str]), batas_stok (int),
    mode_form (None | 'tambah' | 'edit'), edit_product (Product|None),
    form_data (dict|None, isi form saat validasi gagal), error (str|None)"""
    produk = list(db.scalars(select(Product).order_by(Product.id)))
    kategori = sorted(set(config.KATEGORI_DEFAULT) | {p.kategori for p in produk})
    ctx = {
        "products": produk,
        "total_produk": len(produk),
        "kategori_list": kategori,
        "batas_stok": STOK_MENIPIS,
        "mode_form": mode_form,
        "edit_product": edit_product,
        "form_data": form_data,
        "error": error,
    }
    return render(request, "admin_products.html", ctx, user, status_code=status_code)


@router.get("")
def list_products(
    request: Request,
    edit: str = "",
    tambah: str = "",
    db: Session = Depends(get_db),
    user: User = Depends(admin_required),
):
    """Read. Query opsional: ?edit=<id> membuka form edit, ?tambah=1 membuka form tambah."""
    if edit.isdigit():
        produk = db.get(Product, int(edit))
        if produk is None:
            flash(request, "Produk tidak ditemukan.", "error")
            return RedirectResponse("/admin/products", status_code=303)
        form = {
            "nama_produk": produk.nama_produk, "kategori": produk.kategori, "deskripsi": produk.deskripsi,
            "harga_gbp": f"{produk.harga_gbp:.2f}", "stok": str(produk.stok), "image_url": produk.image_url or "",
        }
        return _render_list(request, db, user, "edit", produk, form)
    if tambah:
        return _render_list(request, db, user, "tambah")
    return _render_list(request, db, user)


@router.post("/create")
def create_product(
    request: Request,
    nama_produk: str = Form(""),
    kategori: str = Form(""),
    deskripsi: str = Form(""),
    harga_gbp: str = Form(""),
    stok: str = Form(""),
    image_url: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(admin_required),
):
    form = {"nama_produk": nama_produk, "kategori": kategori, "deskripsi": deskripsi,
            "harga_gbp": harga_gbp, "stok": stok, "image_url": image_url}
    try:
        data = _validasi(nama_produk, kategori, deskripsi, harga_gbp, stok, image_url)
    except ValueError as e:
        return _render_list(request, db, user, "tambah", None, form, str(e), status_code=400)
    db.add(Product(**data))
    db.commit()
    flash(request, f"Produk '{data['nama_produk']}' berhasil ditambahkan.")
    return RedirectResponse("/admin/products", status_code=303)


@router.post("/{product_id}/update")
def update_product(
    request: Request,
    product_id: int,
    nama_produk: str = Form(""),
    kategori: str = Form(""),
    deskripsi: str = Form(""),
    harga_gbp: str = Form(""),
    stok: str = Form(""),
    image_url: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(admin_required),
):
    produk = db.get(Product, product_id)
    if produk is None:
        flash(request, "Produk tidak ditemukan.", "error")
        return RedirectResponse("/admin/products", status_code=303)
    form = {"nama_produk": nama_produk, "kategori": kategori, "deskripsi": deskripsi,
            "harga_gbp": harga_gbp, "stok": stok, "image_url": image_url}
    try:
        data = _validasi(nama_produk, kategori, deskripsi, harga_gbp, stok, image_url)
    except ValueError as e:
        return _render_list(request, db, user, "edit", produk, form, str(e), status_code=400)
    for kolom, nilai in data.items():
        setattr(produk, kolom, nilai)
    db.commit()
    flash(request, f"Produk '{produk.nama_produk}' berhasil diperbarui.")
    return RedirectResponse("/admin/products", status_code=303)


@router.post("/{product_id}/delete")
def delete_product(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(admin_required),
):
    produk = db.get(Product, product_id)
    if produk is None:
        flash(request, "Produk tidak ditemukan.", "error")
    else:
        nama = produk.nama_produk
        db.delete(produk)  # order_items.product_id otomatis NULL (ON DELETE SET NULL)
        db.commit()
        flash(request, f"Produk '{nama}' dihapus dari katalog.", "info")
    return RedirectResponse("/admin/products", status_code=303)
