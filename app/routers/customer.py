"""Fitur customer: /shop, /cart (CRUD keranjang + checkout), /my-orders (CRUD riwayat)."""
from typing import Dict, List, Optional, Tuple

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..deps import current_user_optional, customer_required, flash, get_cart, render, save_cart
from ..models import (
    STATUS_DIPROSES,
    STATUS_MENUNGGU,
    Order,
    OrderItem,
    Product,
    User,
)
from ..utils import parse_int, safe_next

router = APIRouter(tags=["customer"])

MAKS_QTY_PER_ITEM = 99


def _redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


# ---------------------------------------------------------------------------
# Katalog produk
# ---------------------------------------------------------------------------
@router.get("/shop")
def shop(
    request: Request,
    q: str = "",
    kategori: str = "",
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(current_user_optional),
):
    """Template shop.html -> context:
    produk (list[Product]), kategori_list (list[str]), q (str), kategori_aktif (str),
    jumlah_hasil (int), cart_qty (dict {product_id: qty di keranjang})"""
    q = q.strip()
    kategori = kategori.strip()
    stmt = select(Product)
    if q:
        pola = f"%{q}%"
        stmt = stmt.where(or_(Product.nama_produk.ilike(pola), Product.deskripsi.ilike(pola)))
    if kategori:
        stmt = stmt.where(Product.kategori == kategori)
    produk = list(db.scalars(stmt.order_by(Product.id)))
    kategori_list = list(db.scalars(select(Product.kategori).distinct().order_by(Product.kategori)))
    ctx = {
        "produk": produk,
        "kategori_list": kategori_list,
        "q": q,
        "kategori_aktif": kategori,
        "jumlah_hasil": len(produk),
        "cart_qty": get_cart(request),
    }
    return render(request, "shop.html", ctx, user)


# ---------------------------------------------------------------------------
# Keranjang (disimpan di session)
# ---------------------------------------------------------------------------
def _susun_keranjang(db: Session, cart: Dict[int, int]) -> Tuple[List[dict], float, Dict[int, int]]:
    """Kembalikan (items, total, cart_bersih). Produk yang sudah dihapus admin dibuang."""
    if not cart:
        return [], 0.0, {}
    produk = {p.id: p for p in db.scalars(select(Product).where(Product.id.in_(list(cart.keys()))))}
    items, bersih, total = [], {}, 0.0
    for pid, qty in cart.items():
        p = produk.get(pid)
        if p is None:
            continue
        subtotal = round(p.harga_gbp * qty, 2)
        items.append({"product": p, "quantity": qty, "subtotal": subtotal, "melebihi_stok": qty > p.stok})
        bersih[pid] = qty
        total += subtotal
    return items, round(total, 2), bersih


@router.get("/cart")
def cart_page(request: Request, db: Session = Depends(get_db), user: User = Depends(customer_required)):
    """Template cart.html -> context:
    items (list[dict: product, quantity, subtotal, melebihi_stok]), total (float),
    ada_masalah_stok (bool)"""
    cart = get_cart(request)
    items, total, bersih = _susun_keranjang(db, cart)
    if bersih != cart:
        save_cart(request, bersih)
    ctx = {
        "items": items,
        "total": total,
        "ada_masalah_stok": any(i["melebihi_stok"] for i in items),
    }
    return render(request, "cart.html", ctx, user)


@router.post("/cart/add")
def cart_add(
    request: Request,
    product_id: str = Form(""),
    quantity: str = Form("1"),
    next: str = Form("/shop"),
    db: Session = Depends(get_db),
    user: User = Depends(customer_required),
):
    tujuan = safe_next(next, "/shop")
    try:
        pid = parse_int(product_id, "Produk", 1)
        qty = parse_int(quantity, "Jumlah", 1, MAKS_QTY_PER_ITEM)
    except ValueError as e:
        flash(request, str(e), "error")
        return _redirect(tujuan)

    produk = db.get(Product, pid)
    if produk is None:
        flash(request, "Produk tidak ditemukan.", "error")
        return _redirect(tujuan)
    if produk.stok <= 0:
        flash(request, f"Maaf, '{produk.nama_produk}' sedang habis.", "error")
        return _redirect(tujuan)

    cart = get_cart(request)
    baru = cart.get(pid, 0) + qty
    if baru > produk.stok:
        baru = produk.stok
        flash(request, f"Jumlah '{produk.nama_produk}' disesuaikan dengan stok tersedia ({produk.stok}).", "warning")
    else:
        flash(request, f"'{produk.nama_produk}' ditambahkan ke keranjang.")
    cart[pid] = baru
    save_cart(request, cart)
    return _redirect(tujuan)


@router.post("/cart/update")
def cart_update(
    request: Request,
    product_id: str = Form(""),
    quantity: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(customer_required),
):
    try:
        pid = parse_int(product_id, "Produk", 1)
        qty = parse_int(quantity, "Jumlah", 0, MAKS_QTY_PER_ITEM)
    except ValueError as e:
        flash(request, str(e), "error")
        return _redirect("/cart")

    cart = get_cart(request)
    if pid not in cart:
        flash(request, "Item tidak ada di keranjang.", "error")
        return _redirect("/cart")

    if qty == 0:
        cart.pop(pid)
        flash(request, "Item dihapus dari keranjang.", "info")
    else:
        produk = db.get(Product, pid)
        if produk is None:
            cart.pop(pid)
            flash(request, "Produk sudah tidak tersedia dan dihapus dari keranjang.", "warning")
        elif produk.stok <= 0:
            cart.pop(pid)
            flash(request, f"Maaf, '{produk.nama_produk}' sedang habis dan dihapus dari keranjang.", "warning")
        elif qty > produk.stok:
            cart[pid] = produk.stok
            flash(request, f"Jumlah '{produk.nama_produk}' disesuaikan dengan stok tersedia ({produk.stok}).", "warning")
        else:
            cart[pid] = qty
            flash(request, "Jumlah item diperbarui.")
    save_cart(request, {k: v for k, v in cart.items() if v > 0})
    return _redirect("/cart")


@router.post("/cart/delete")
def cart_delete(
    request: Request,
    product_id: str = Form(""),
    user: User = Depends(customer_required),
):
    try:
        pid = parse_int(product_id, "Produk", 1)
    except ValueError as e:
        flash(request, str(e), "error")
        return _redirect("/cart")
    cart = get_cart(request)
    if cart.pop(pid, None) is not None:
        flash(request, "Item dihapus dari keranjang.", "info")
    save_cart(request, cart)
    return _redirect("/cart")


@router.post("/cart/checkout")
def cart_checkout(
    request: Request,
    catatan_hadiah: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(customer_required),
):
    cart = get_cart(request)
    if not cart:
        flash(request, "Keranjang Anda masih kosong.", "warning")
        return _redirect("/cart")

    ids = sorted(cart.keys())
    # Kunci baris produk agar stok tidak berubah oleh checkout lain secara bersamaan
    produk = {
        p.id: p
        for p in db.scalars(select(Product).where(Product.id.in_(ids)).order_by(Product.id).with_for_update())
    }
    masalah = []
    for pid in ids:
        p = produk.get(pid)
        if p is None:
            masalah.append("Ada produk di keranjang yang sudah tidak tersedia. Buka keranjang untuk memperbarui.")
        elif p.stok < cart[pid]:
            masalah.append(f"Stok '{p.nama_produk}' tersisa {p.stok}, sedangkan di keranjang {cart[pid]}.")
    if masalah:
        db.rollback()
        for m in dict.fromkeys(masalah):
            flash(request, m, "error")
        return _redirect("/cart")

    order = Order(
        user_id=user.id,
        catatan_hadiah=catatan_hadiah.strip()[:500] or None,
        status=STATUS_MENUNGGU,
        total_gbp=0.0,
    )
    total = 0.0
    for pid in ids:
        p, qty = produk[pid], cart[pid]
        order.items.append(OrderItem(product_id=p.id, nama_produk=p.nama_produk, harga_gbp=p.harga_gbp, quantity=qty))
        p.stok -= qty
        total += p.harga_gbp * qty
    order.total_gbp = round(total, 2)
    db.add(order)
    db.commit()

    request.session["cart"] = {}
    flash(request, f"Checkout berhasil! Pesanan #{order.id} menunggu konfirmasi.")
    return _redirect("/my-orders")


# ---------------------------------------------------------------------------
# Riwayat pesanan & profil
# ---------------------------------------------------------------------------
def _order_milik(db: Session, order_id: int, user: User) -> Optional[Order]:
    order = db.scalar(
        select(Order).where(Order.id == order_id, Order.user_id == user.id).options(selectinload(Order.items))
    )
    return order


@router.get("/my-orders")
def my_orders(request: Request, db: Session = Depends(get_db), user: User = Depends(customer_required)):
    """Template my_orders.html -> context:
    orders (list[Order], terbaru dulu; order.items, order.jumlah_item, order.status),
    ringkasan (dict: jumlah_order, total_belanja, terakhir datetime|None),
    status_bisa_edit (tuple status yang catatannya boleh diubah),
    status_bisa_batal (str status yang boleh dibatalkan)"""
    orders = list(db.scalars(
        select(Order).where(Order.user_id == user.id)
        .options(selectinload(Order.items)).order_by(Order.created_at.desc(), Order.id.desc())
    ))
    ctx = {
        "orders": orders,
        "ringkasan": {
            "jumlah_order": len(orders),
            "total_belanja": round(sum(o.total_gbp for o in orders), 2),
            "terakhir": orders[0].created_at if orders else None,
        },
        "status_bisa_edit": (STATUS_MENUNGGU, STATUS_DIPROSES),
        "status_bisa_batal": STATUS_MENUNGGU,
    }
    return render(request, "my_orders.html", ctx, user)


@router.post("/my-orders/{order_id}/catatan")
def update_catatan(
    request: Request,
    order_id: int,
    catatan_hadiah: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(customer_required),
):
    order = _order_milik(db, order_id, user)
    if order is None:
        flash(request, "Pesanan tidak ditemukan.", "error")
    elif order.status not in (STATUS_MENUNGGU, STATUS_DIPROSES):
        flash(request, "Catatan hanya bisa diubah pada pesanan yang belum dikirim.", "error")
    else:
        order.catatan_hadiah = catatan_hadiah.strip()[:500] or None
        db.commit()
        flash(request, f"Catatan ucapan pesanan #{order_id} diperbarui.")
    return _redirect("/my-orders")


@router.post("/my-orders/{order_id}/cancel")
def cancel_order(
    request: Request,
    order_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(customer_required),
):
    order = _order_milik(db, order_id, user)
    if order is None:
        flash(request, "Pesanan tidak ditemukan.", "error")
    elif order.status != STATUS_MENUNGGU:
        flash(request, f"Hanya pesanan berstatus '{STATUS_MENUNGGU}' yang bisa dibatalkan.", "error")
    else:
        for item in order.items:  # kembalikan stok
            if item.product_id is not None:
                produk = db.get(Product, item.product_id)
                if produk is not None:
                    produk.stok += item.quantity
        db.delete(order)
        db.commit()
        flash(request, f"Pesanan #{order_id} dibatalkan dan stok dikembalikan.", "info")
    return _redirect("/my-orders")
