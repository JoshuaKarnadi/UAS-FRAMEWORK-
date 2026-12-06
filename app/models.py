"""Model ORM SQLAlchemy untuk YUBIEM Gift Shop."""
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

ROLE_ADMIN = "admin"
ROLE_CUSTOMER = "customer"

STATUS_MENUNGGU = "Menunggu Konfirmasi"
STATUS_DIPROSES = "Diproses"
STATUS_DIKIRIM = "Dikirim"
STATUS_SELESAI = "Selesai"
STATUS_LIST = [STATUS_MENUNGGU, STATUS_DIPROSES, STATUS_DIKIRIM, STATUS_SELESAI]

SUMBER_TOKO = "Transaksi Toko"
SUMBER_MANUAL = "Simulasi Manual"

STOK_MENIPIS = 5


def utcnow() -> datetime:
    """Waktu UTC (naive) untuk kolom created_at."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default=ROLE_CUSTOMER)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    orders: Mapped[List["Order"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    segmentasi: Mapped[List["SegmentasiHasil"]] = relationship(
        back_populates="user", passive_deletes=True
    )

    @property
    def is_admin(self) -> bool:
        return self.role == ROLE_ADMIN


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama_produk: Mapped[str] = mapped_column(String(150))
    kategori: Mapped[str] = mapped_column(String(60), index=True)
    deskripsi: Mapped[str] = mapped_column(Text, default="")
    harga_gbp: Mapped[float] = mapped_column(Float)
    stok: Mapped[int] = mapped_column(Integer, default=0)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    @property
    def status_stok(self) -> str:
        if self.stok <= 0:
            return "Habis"
        if self.stok <= STOK_MENIPIS:
            return "Stok Menipis"
        return "Tersedia"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    total_gbp: Mapped[float] = mapped_column(Float, default=0.0)
    catatan_hadiah: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(40), default=STATUS_MENUNGGU)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    user: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[List["OrderItem"]] = relationship(
        back_populates="order", cascade="all, delete-orphan", passive_deletes=True
    )

    @property
    def jumlah_item(self) -> int:
        return sum(i.quantity for i in self.items)


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), index=True
    )
    # product_id boleh NULL agar riwayat tetap utuh jika produk dihapus admin
    product_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    nama_produk: Mapped[str] = mapped_column(String(150))  # snapshot nama saat checkout
    harga_gbp: Mapped[float] = mapped_column(Float)  # snapshot harga saat checkout
    quantity: Mapped[int] = mapped_column(Integer, default=1)

    order: Mapped["Order"] = relationship(back_populates="items")
    product: Mapped[Optional["Product"]] = relationship()

    @property
    def subtotal(self) -> float:
        return round(self.harga_gbp * self.quantity, 2)


class SegmentasiHasil(Base):
    __tablename__ = "segmentasi_hasil"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama_pelanggan: Mapped[str] = mapped_column(String(100))
    sumber_data: Mapped[str] = mapped_column(String(30), default=SUMBER_MANUAL)
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    recency: Mapped[int] = mapped_column(Integer)
    frequency: Mapped[int] = mapped_column(Integer)
    monetary: Mapped[float] = mapped_column(Float)
    cluster: Mapped[int] = mapped_column(Integer)
    segmen: Mapped[str] = mapped_column(String(30), index=True)
    strategi: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    user: Mapped[Optional["User"]] = relationship(back_populates="segmentasi")
