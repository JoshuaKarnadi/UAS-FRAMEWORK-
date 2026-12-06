"""Konfigurasi koneksi database PostgreSQL (SQLAlchemy 2.x)."""
import os
from typing import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:admin@localhost:5432/yubiem_db",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Base class seluruh model SQLAlchemy."""


def get_db() -> Iterator[Session]:
    """Dependency FastAPI: satu session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_database_exists() -> None:
    """Buat database `yubiem_db` otomatis jika belum ada (khusus PostgreSQL)."""
    url = make_url(DATABASE_URL)
    if not url.drivername.startswith("postgresql") or not url.database:
        return
    admin_engine = create_engine(
        url.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    try:
        with admin_engine.connect() as conn:
            ada = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :n"),
                {"n": url.database},
            ).scalar()
            if not ada:
                conn.execute(text(f'CREATE DATABASE "{url.database}"'))
                print(f"[DB] Database '{url.database}' berhasil dibuat.")
    finally:
        admin_engine.dispose()


def init_db() -> None:
    """Pastikan database ada, lalu buat seluruh tabel."""
    ensure_database_exists()
    from . import models  # noqa: F401  (registrasi model ke Base.metadata)

    Base.metadata.create_all(bind=engine)
