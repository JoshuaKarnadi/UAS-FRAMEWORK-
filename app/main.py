"""Entry point FastAPI - YUBIEM Gift Shop.

Jalankan:  uvicorn app.main:app --reload
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from . import config
from .deps import RedirectTo, flash
from .routers import (
    admin_dashboard,
    admin_products,
    admin_segmentasi,
    auth,
    customer,
    public,
)
from .seed import run_seed

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: buat database/tabel bila perlu, lalu isi data awal (idempoten)
    try:
        run_seed()
    except OperationalError as e:
        print(
            "\n[DB] Tidak bisa terhubung ke PostgreSQL. Pastikan server berjalan dan "
            "DATABASE_URL benar (default: postgresql://postgres:postgres@localhost:5432/yubiem_db).\n"
        )
        raise e
    yield


app = FastAPI(title=config.NAMA_TOKO, lifespan=lifespan)

app.add_middleware(
    SessionMiddleware,
    secret_key=config.SECRET_KEY,
    session_cookie="yubiem_session",
    max_age=config.SESSION_MAX_AGE,
    same_site="lax",
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

app.include_router(public.router)
app.include_router(auth.router)
app.include_router(customer.router)
app.include_router(admin_dashboard.router)
app.include_router(admin_products.router)
app.include_router(admin_segmentasi.router)


@app.exception_handler(RedirectTo)
async def redirect_handler(request: Request, exc: RedirectTo):
    return RedirectResponse(exc.url, status_code=303)


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    """Halaman tidak ada / metode salah -> kembali ke beranda dengan pesan (kecuali file static)."""
    if exc.status_code in (404, 405) and not request.url.path.startswith("/static"):
        flash(request, "Halaman tidak ditemukan.", "error")
        return RedirectResponse("/", status_code=303)
    return await http_exception_handler(request, exc)
