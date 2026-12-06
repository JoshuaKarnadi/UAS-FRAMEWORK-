"""Autentikasi: /login, /register, /logout (session/cookie, 2 role)."""
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import current_user_optional, flash, render
from ..models import ROLE_CUSTOMER, User
from ..security import hash_password, verify_password
from ..utils import EMAIL_RE, safe_next

router = APIRouter(tags=["auth"])


def _redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


def _beranda(user: User) -> str:
    return "/admin" if user.is_admin else "/shop"


# --------------------------------- Login ----------------------------------
@router.get("/login")
def login_page(request: Request, next: str = "", user: Optional[User] = Depends(current_user_optional)):
    """Template login.html -> context: next (str), email (str), error (str|None)"""
    if user:
        return _redirect(_beranda(user))
    return render(request, "login.html", {"next": safe_next(next, ""), "email": "", "error": None})


@router.post("/login")
def login_submit(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    next: str = Form(""),
    db: Session = Depends(get_db),
):
    email = email.strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(password, user.password_hash):
        return render(
            request, "login.html",
            {"next": safe_next(next, ""), "email": email, "error": "Email atau password salah."},
            status_code=400,
        )
    request.session.clear()
    request.session["user_id"] = user.id
    flash(request, f"Selamat datang, {user.nama}!")
    tujuan = safe_next(next, "") or _beranda(user)
    if user.is_admin and tujuan.startswith(("/cart", "/my-orders")):
        tujuan = "/admin"
    return _redirect(tujuan)


# -------------------------------- Register --------------------------------
@router.get("/register")
def register_page(request: Request, user: Optional[User] = Depends(current_user_optional)):
    """Template register.html -> context: form (dict nama,email), error (str|None)"""
    if user:
        return _redirect(_beranda(user))
    return render(request, "register.html", {"form": {"nama": "", "email": ""}, "error": None})


@router.post("/register")
def register_submit(
    request: Request,
    nama: str = Form(""),
    email: str = Form(""),
    password: str = Form(""),
    konfirmasi_password: str = Form(""),
    db: Session = Depends(get_db),
):
    nama = " ".join(nama.split())
    email = email.strip().lower()
    form = {"nama": nama, "email": email}

    error = None
    if len(nama) < 2 or len(nama) > 100:
        error = "Nama wajib diisi (2-100 karakter)."
    elif len(email) > 150 or not EMAIL_RE.match(email):
        error = "Format email tidak valid."
    elif len(password) < 6:
        error = "Password minimal 6 karakter."
    elif password != konfirmasi_password:
        error = "Konfirmasi password tidak sama."
    elif db.scalar(select(User.id).where(User.email == email)):
        error = "Email sudah terdaftar. Silakan masuk."

    if error:
        return render(request, "register.html", {"form": form, "error": error}, status_code=400)

    user = User(nama=nama, email=email, password_hash=hash_password(password), role=ROLE_CUSTOMER)
    db.add(user)
    db.commit()
    request.session.clear()
    request.session["user_id"] = user.id
    flash(request, f"Akun berhasil dibuat. Selamat datang, {user.nama}!")
    return _redirect("/shop")


# --------------------------------- Logout ---------------------------------
@router.api_route("/logout", methods=["GET", "POST"])
def logout(request: Request):
    request.session.clear()
    flash(request, "Anda telah keluar. Sampai jumpa!", "info")
    return _redirect("/")
