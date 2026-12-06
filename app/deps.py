"""Dependency & helper bersama: template, session, flash message, cart, auth."""
from pathlib import Path
from typing import Dict, Optional
from urllib.parse import quote

from fastapi import Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import config
from .ai_service import badge_class
from .database import get_db
from .models import User

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
templates.env.globals.update(
    nama_toko=config.NAMA_TOKO,
    tagline=config.TAGLINE,
    badge_class=badge_class,
)
templates.env.filters["gbp"] = lambda v: f"£{float(v or 0):,.2f}"
templates.env.filters["tanggal"] = lambda d: d.strftime("%d %b %Y, %H:%M") if d else "-"
templates.env.filters["tanggal_pendek"] = lambda d: d.strftime("%d %b %Y") if d else "-"


class RedirectTo(Exception):
    """Dilempar dependency untuk memaksa redirect (ditangani di main.py)."""

    def __init__(self, url: str):
        self.url = url


# ------------------------------ Flash message ------------------------------
def flash(request: Request, text: str, kind: str = "success") -> None:
    """kind: success | error | warning | info"""
    pesan = request.session.get("_flash", [])
    pesan.append({"kind": kind, "text": text})
    request.session["_flash"] = pesan


def pop_flash(request: Request) -> list:
    return request.session.pop("_flash", [])


# ---------------------------------- Cart -----------------------------------
def get_cart(request: Request) -> Dict[int, int]:
    """Keranjang di session: {product_id: quantity}."""
    mentah = request.session.get("cart", {})
    hasil: Dict[int, int] = {}
    try:
        for k, v in mentah.items():
            qty = int(v)
            if qty > 0:
                hasil[int(k)] = qty
    except (AttributeError, TypeError, ValueError):
        return {}
    return hasil


def save_cart(request: Request, cart: Dict[int, int]) -> None:
    request.session["cart"] = {str(k): int(v) for k, v in cart.items() if int(v) > 0}


# ----------------------------------- Auth ----------------------------------
def current_user_optional(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    uid = request.session.get("user_id")
    if not uid:
        return None
    user = db.get(User, uid)
    if user is None:
        request.session.pop("user_id", None)
    return user


def login_required(request: Request, user: Optional[User] = Depends(current_user_optional)) -> User:
    if user is None:
        flash(request, "Silakan masuk terlebih dahulu.", "warning")
        if request.method == "GET":
            tujuan = request.url.path + (f"?{request.url.query}" if request.url.query else "")
            raise RedirectTo(f"/login?next={quote(tujuan, safe='')}")
        raise RedirectTo("/login")
    return user


def admin_required(request: Request, user: User = Depends(login_required)) -> User:
    if not user.is_admin:
        flash(request, "Halaman ini khusus admin.", "error")
        raise RedirectTo("/shop")
    return user


def customer_required(request: Request, user: User = Depends(login_required)) -> User:
    if user.is_admin:
        flash(request, "Akun admin tidak memiliki keranjang atau riwayat belanja. Gunakan dashboard admin.", "warning")
        raise RedirectTo("/admin")
    return user


# --------------------------------- Render ----------------------------------
def render(request: Request, name: str, context: Optional[dict] = None,
           user: Optional[User] = None, status_code: int = 200):
    """Render template dengan konteks dasar yang selalu tersedia di base.html:
    user, flash_messages, cart_count, path (+ nama_toko, tagline sebagai global)."""
    ctx = {
        "request": request,
        "user": user,
        "flash_messages": pop_flash(request),
        "cart_count": sum(get_cart(request).values()),
        "path": request.url.path,
    }
    if context:
        ctx.update(context)
    return templates.TemplateResponse(request, name, ctx, status_code=status_code)
