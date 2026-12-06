"""Dashboard admin (/admin) + pembaruan status pesanan."""
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from ..ai_service import SEGMEN_URUTAN, distribusi_segmen, model_tersedia
from ..database import get_db
from ..deps import admin_required, flash, render
from ..models import (
    ROLE_CUSTOMER,
    STATUS_LIST,
    STOK_MENIPIS,
    Order,
    Product,
    SegmentasiHasil,
    User,
)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("")
def admin_dashboard(request: Request, db: Session = Depends(get_db), user: User = Depends(admin_required)):
    """Template admin_dashboard.html -> context:
    total_produk, total_pesanan, total_customer, total_segmentasi (int),
    total_pendapatan (float, GBP), distribusi (dict segmen -> jumlah, urut SEGMEN_URUTAN),
    persen_segmen (dict segmen -> persen 0-100), segmen_urutan (list[str]),
    pesanan_terbaru (list[Order] maks 8; order.user, order.items), status_list (list[str]),
    produk_menipis (list[Product] stok <= batas), batas_stok (int), model_tersedia (bool)"""
    total_produk = db.scalar(select(func.count(Product.id))) or 0
    total_pesanan, total_pendapatan = db.execute(
        select(func.count(Order.id), func.coalesce(func.sum(Order.total_gbp), 0.0))
    ).one()
    total_customer = db.scalar(select(func.count(User.id)).where(User.role == ROLE_CUSTOMER)) or 0
    total_segmentasi = db.scalar(select(func.count(SegmentasiHasil.id))) or 0

    distribusi = distribusi_segmen(db)
    total_dist = sum(distribusi.values())
    persen = {s: (round(n * 100 / total_dist, 1) if total_dist else 0.0) for s, n in distribusi.items()}

    pesanan_terbaru = list(db.scalars(
        select(Order).options(selectinload(Order.user), selectinload(Order.items))
        .order_by(Order.created_at.desc(), Order.id.desc()).limit(8)
    ))
    produk_menipis = list(db.scalars(
        select(Product).where(Product.stok <= STOK_MENIPIS).order_by(Product.stok, Product.id).limit(6)
    ))
    ctx = {
        "total_produk": total_produk,
        "total_pesanan": int(total_pesanan),
        "total_customer": total_customer,
        "total_segmentasi": total_segmentasi,
        "total_pendapatan": round(float(total_pendapatan), 2),
        "distribusi": distribusi,
        "persen_segmen": persen,
        "segmen_urutan": SEGMEN_URUTAN,
        "pesanan_terbaru": pesanan_terbaru,
        "status_list": STATUS_LIST,
        "produk_menipis": produk_menipis,
        "batas_stok": STOK_MENIPIS,
        "model_tersedia": model_tersedia(),
    }
    return render(request, "admin_dashboard.html", ctx, user)


@router.post("/orders/{order_id}/status")
def update_status_pesanan(
    request: Request,
    order_id: int,
    status: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(admin_required),
):
    order = db.get(Order, order_id)
    if order is None:
        flash(request, "Pesanan tidak ditemukan.", "error")
    elif status not in STATUS_LIST:
        flash(request, "Status tidak valid.", "error")
    else:
        order.status = status
        db.commit()
        flash(request, f"Status pesanan #{order_id} diubah menjadi '{status}'.")
    return RedirectResponse("/admin", status_code=303)
