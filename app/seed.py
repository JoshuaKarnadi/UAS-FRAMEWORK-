"""Seeder data awal: akun demo, produk hadiah Natal khas Inggris, dan riwayat order demo."""
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import SessionLocal, init_db
from .models import (
    ROLE_ADMIN,
    ROLE_CUSTOMER,
    STATUS_DIKIRIM,
    STATUS_DIPROSES,
    STATUS_MENUNGGU,
    STATUS_SELESAI,
    Order,
    OrderItem,
    Product,
    User,
    utcnow,
)
from .security import hash_password

DEMO_USERS = [
    {"nama": "Admin YUBIEM", "email": "admin@albionnoel.com",
     "password": "admin123", "role": ROLE_ADMIN},
    {"nama": "Joshua Yovany Karnadi", "email": "joshua@example.com",
     "password": "user123", "role": ROLE_CUSTOMER},
    {"nama": "Jovan Sebastian", "email": "jovan@example.com",
     "password": "user123", "role": ROLE_CUSTOMER},
]

IMG = "/static/img/products"

DEMO_PRODUCTS = [
    {"nama_produk": "Traditional Christmas Pudding 454g", "kategori": "Makanan & Manisan",
     "deskripsi": "Puding Natal klasik berisi buah kering, rempah, dan sedikit brandy, "
                  "dikukus perlahan sesuai resep tradisional Inggris. Sajikan hangat dengan brandy butter.",
     "harga_gbp": 14.50, "stok": 40, "image_url": f"{IMG}/christmas-pudding.svg"},
    {"nama_produk": "Mince Pies Gift Box (12 pcs)", "kategori": "Makanan & Manisan",
     "deskripsi": "Dua belas mince pie berkulit mentega renyah dengan isian buah dan rempah. "
                  "Camilan wajib di meja Natal Inggris.",
     "harga_gbp": 9.95, "stok": 60, "image_url": f"{IMG}/mince-pies.svg"},
    {"nama_produk": "Scottish Shortbread Tartan Tin", "kategori": "Makanan & Manisan",
     "deskripsi": "Kue shortbread mentega dalam kaleng motif tartan merah. "
                  "Kalengnya cantik untuk disimpan lagi setelah isinya habis.",
     "harga_gbp": 8.95, "stok": 55, "image_url": f"{IMG}/shortbread-tin.svg"},
    {"nama_produk": "Earl Grey & Winter Spice Tea Tin", "kategori": "Minuman",
     "deskripsi": "Teh Earl Grey beraroma jeruk bergamot dengan kayu manis dan cengkih. "
                  "Isi 40 kantong teh dalam kaleng bergaya klasik.",
     "harga_gbp": 7.50, "stok": 70, "image_url": f"{IMG}/tea-tin.svg"},
    {"nama_produk": "Luxury Christmas Crackers (Set of 6)", "kategori": "Dekorasi & Pesta",
     "deskripsi": "Enam cracker Natal berisi mahkota kertas, lelucon, dan hadiah kecil. "
                  "Tradisi meja makan Natal ala Inggris.",
     "harga_gbp": 12.00, "stok": 45, "image_url": f"{IMG}/christmas-crackers.svg"},
    {"nama_produk": "Lambswool Tartan Scarf", "kategori": "Fashion",
     "deskripsi": "Syal wol domba lembut bermotif tartan merah-hijau, hangat untuk musim dingin. "
                  "Ukuran 180 x 30 cm.",
     "harga_gbp": 24.00, "stok": 25, "image_url": f"{IMG}/tartan-scarf.svg"},
    {"nama_produk": "Wooden Nutcracker Soldier Figurine", "kategori": "Dekorasi & Pesta",
     "deskripsi": "Patung prajurit pemecah kacang dari kayu, tinggi 30 cm, dicat tangan. "
                  "Pajangan Natal klasik untuk rak atau meja.",
     "harga_gbp": 19.50, "stok": 18, "image_url": f"{IMG}/nutcracker.svg"},
    {"nama_produk": "Pine & Cinnamon Scented Candle", "kategori": "Dekorasi & Pesta",
     "deskripsi": "Lilin aromaterapi beraroma pinus dan kayu manis dalam gelas bening bertutup emas. "
                  "Menyala sekitar 45 jam.",
     "harga_gbp": 11.00, "stok": 35, "image_url": f"{IMG}/scented-candle.svg"},
    {"nama_produk": "Classic English Christmas Hamper", "kategori": "Hamper",
     "deskripsi": "Keranjang hamper berisi puding Natal, mince pies, shortbread, teh, dan cokelat. "
                  "Pilihan lengkap untuk hadiah keluarga atau kolega.",
     "harga_gbp": 59.00, "stok": 12, "image_url": f"{IMG}/christmas-hamper.svg"},
    {"nama_produk": "Robin Redbreast Ornament Set (3 pcs)", "kategori": "Dekorasi & Pesta",
     "deskripsi": "Tiga ornamen burung robin dari kaca tiup dengan finishing glitter emas. "
                  "Robin adalah ikon kartu Natal Inggris.",
     "harga_gbp": 13.25, "stok": 4, "image_url": f"{IMG}/robin-ornaments.svg"},
]

# Riwayat order demo: (hari_lalu, [(nama_produk, qty)], catatan, status)
DEMO_ORDERS = {
    "joshua@example.com": [
        (2, [("Classic English Christmas Hamper", 1), ("Earl Grey & Winter Spice Tea Tin", 2)],
         "Selamat Natal untuk keluarga di rumah!", STATUS_MENUNGGU),
        (35, [("Lambswool Tartan Scarf", 1), ("Pine & Cinnamon Scented Candle", 2)],
         "Merry Christmas, semoga hangat selalu.", STATUS_SELESAI),
        (90, [("Mince Pies Gift Box (12 pcs)", 3), ("Scottish Shortbread Tartan Tin", 2)],
         None, STATUS_SELESAI),
    ],
    "jovan@example.com": [
        (20, [("Wooden Nutcracker Soldier Figurine", 1), ("Robin Redbreast Ornament Set (3 pcs)", 1)],
         "Untuk dekorasi pohon Natal.", STATUS_DIKIRIM),
        (150, [("Luxury Christmas Crackers (Set of 6)", 1)], None, STATUS_SELESAI),
    ],
}


def seed_users(db: Session) -> None:
    for u in DEMO_USERS:
        ada = db.scalar(select(User).where(User.email == u["email"]))
        if ada:
            continue
        db.add(User(nama=u["nama"], email=u["email"],
                    password_hash=hash_password(u["password"]), role=u["role"]))
    db.commit()


def seed_products(db: Session) -> None:
    if db.scalar(select(func.count(Product.id))):
        return  # katalog sudah terisi; jangan timpa data admin
    db.add_all([Product(**p) for p in DEMO_PRODUCTS])
    db.commit()


def seed_orders(db: Session) -> None:
    """Order demo agar Mode 1 segmentasi (pelanggan toko) langsung bisa dicoba."""
    if db.scalar(select(func.count(Order.id))):
        return
    produk = {p.nama_produk: p for p in db.scalars(select(Product))}
    for email, daftar in DEMO_ORDERS.items():
        user = db.scalar(select(User).where(User.email == email))
        if not user:
            continue
        for hari_lalu, item_list, catatan, status in daftar:
            order = Order(user_id=user.id, catatan_hadiah=catatan, status=status,
                          created_at=utcnow() - timedelta(days=hari_lalu))
            total = 0.0
            for nama, qty in item_list:
                p = produk.get(nama)
                if not p:
                    continue
                order.items.append(OrderItem(product_id=p.id, nama_produk=p.nama_produk,
                                             harga_gbp=p.harga_gbp, quantity=qty))
                total += p.harga_gbp * qty
            order.total_gbp = round(total, 2)
            db.add(order)
    db.commit()


def seed_all(db: Session) -> None:
    seed_users(db)
    seed_products(db)
    seed_orders(db)


def run_seed() -> None:
    """Dipanggil saat startup aplikasi: buat tabel lalu isi data awal (idempoten)."""
    init_db()
    with SessionLocal() as db:
        seed_all(db)


if __name__ == "__main__":
    run_seed()
    print("Seeder selesai.")
