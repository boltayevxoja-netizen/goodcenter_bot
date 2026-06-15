import aiosqlite
from config import DB_PATH

# ══════════════════════════════════════════════════════
#  Database init
# ══════════════════════════════════════════════════════

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id   INTEGER PRIMARY KEY,
                username  TEXT,
                full_name TEXT,
                lang      TEXT DEFAULT 'uz',
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS laptops (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                name     TEXT NOT NULL,
                specs    TEXT,
                price    TEXT,
                photo_id TEXT,
                active   INTEGER DEFAULT 1
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER,
                laptop_id  INTEGER,
                cust_name  TEXT,
                phone      TEXT,
                address    TEXT,
                status     TEXT DEFAULT 'new',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

    # Boshlang'ich noutbuklarni yuklash (faqat bir marta)
    await seed_laptops()


async def seed_laptops():
    """Dastlabki noutbuklarni bazaga yozish (agar bo'sh bo'lsa)."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM laptops")
        count = (await cur.fetchone())[0]
        if count > 0:
            return

        initial = [
            # category, name, specs, price, photo_id
            ("gaming", "Acer Nitro V15",
             "i7-13620H / DDR5 16gb / SSD 512gb / RTX 4060 8gb / 15.6 FHD IPS 144hz",
             "888$", None),

            ("business", "Surface Laptop 4",
             "i5-1145G7 / DDR4 8gb / SSD 256gb / 14\" 2.5K TOUCH",
             "250$", None),
            ("business", "HP EliteBook",
             "Ultra 5-135U / DDR5 16gb / SSD 256gb / 14\" WUXGA IPS / X360 TOUCH",
             "580$", None),
            ("business", "HP OmniBook 7",
             "Ultra 7 256V / DDR5 16gb / SSD 512gb / 16\" WUXGA IPS / X360 Touch",
             "712$", None),
            ("business", "OmniBook 5",
             "Snapdragon X Plus / RAM 16Gb DDR5 / SSD 256Gb / 16\" WUXGA OLED / Touchscreen / Backlit Keyboard / Copilot PC / Face ID",
             "560$", None),
            ("business", "Lenovo ThinkBook",
             "R7-7730U / DDR4 16gb / SSD 256gb / 16\" WUXGA IPS / X360 Touch",
             "399$", None),
            ("business", "MacBook Air M1",
             "Apple M1 / Display 13\" Retina / RAM 16gb / SSD 512gb",
             "550$", None),
            ("business", "Microsoft Surface Laptop 4 i7",
             "i7-1185G7 / DDR4 16gb / SSD 256gb / 14\" 2.5K Touch",
             None, None),
            ("business", "Asus ZenBook 14X",
             "R7-8840HS / RAM 16Gb DDR5 / SSD 512Gb / 14\" FHD OLED / Touchscreen / Backlit Keyboard / Metallic Korpus",
             "649$", None),
            ("business", "Lenovo Yoga Slim 7",
             "R5-8640HS / RAM 8Gb DDR5 / SSD 512Gb / 14\" WUXGA IPS / X360 TouchScreen / Backlit Keyboard / Face ID / Touch ID / Metallic Korpus",
             "440$", None),

            ("office", "HP Laptop",
             "i5-1335U / DDR4 8gb / SSD 512gb / MX550 2gb / 15.6\" FHD IPS",
             "380$", None),
            ("office", "Asus X509JB",
             "i5-1035G1 / DDR4 8gb / SSD 256gb / MX110 2gb / 15.6\" FHD",
             "199$", None),
            ("office", "Lenovo IdeaPad 3",
             "i3-1115G4 / DDR4 12gb / SSD 256gb / HDD 1tb / 15.6\" FHD",
             "150$", None),
            ("office", "Surface Go",
             "i5-1035G4 / DDR4 16gb / SSD 128gb / 12.4\" 2.5K / Touch",
             "277$", None),
            ("office", "Asus ExpertBook",
             "i5-1135G7 / DDR4 8gb / SSD 512gb / 15.6\" FHD IPS",
             "290$", None),
            ("office", "Asus VivoBook 15",
             "i3-1215U / DDR4 8gb / SSD 256gb / 15.6\" FHD / Backlit Keyboard",
             "249$", None),
        ]

        await db.executemany(
            "INSERT INTO laptops (category, name, specs, price, photo_id) VALUES (?,?,?,?,?)",
            initial
        )
        await db.commit()


# ══════════════════════════════════════════════════════
#  Users
# ══════════════════════════════════════════════════════

async def upsert_user(user_id: int, username: str, full_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO users (user_id, username, full_name)
               VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, full_name=excluded.full_name""",
            (user_id, username, full_name)
        )
        await db.commit()


async def get_user_lang(user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT lang FROM users WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return row[0] if row else "uz"


async def set_user_lang(user_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET lang=? WHERE user_id=?", (lang, user_id)
        )
        await db.commit()


async def get_all_user_ids() -> list[int]:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT user_id FROM users")
        rows = await cur.fetchall()
        return [r[0] for r in rows]


async def count_users() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM users")
        return (await cur.fetchone())[0]


# ══════════════════════════════════════════════════════
#  Laptops
# ══════════════════════════════════════════════════════

async def get_laptops_by_category(category: str) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM laptops WHERE category=? AND active=1", (category,)
        )
        rows = await cur.fetchall()
        return [dict(r) for r in rows]


async def get_laptop_by_id(laptop_id: int) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM laptops WHERE id=?", (laptop_id,))
        row = await cur.fetchone()
        return dict(row) if row else None


async def add_laptop(category: str, name: str, specs: str, price: str | None, photo_id: str | None) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO laptops (category, name, specs, price, photo_id) VALUES (?,?,?,?,?)",
            (category, name, specs, price, photo_id)
        )
        await db.commit()
        return cur.lastrowid


async def delete_laptop(laptop_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "UPDATE laptops SET active=0 WHERE id=? AND active=1", (laptop_id,)
        )
        await db.commit()
        return cur.rowcount > 0


async def count_laptops() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM laptops WHERE active=1")
        return (await cur.fetchone())[0]


# ══════════════════════════════════════════════════════
#  Orders
# ══════════════════════════════════════════════════════

async def create_order(user_id: int, laptop_id: int, cust_name: str, phone: str, address: str) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO orders (user_id, laptop_id, cust_name, phone, address) VALUES (?,?,?,?,?)",
            (user_id, laptop_id, cust_name, phone, address)
        )
        await db.commit()
        return cur.lastrowid


async def get_user_orders(user_id: int) -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("""
            SELECT o.id, o.cust_name, o.phone, o.address, o.status, o.created_at,
                   l.name as laptop_name, l.price as laptop_price
            FROM orders o
            LEFT JOIN laptops l ON o.laptop_id = l.id
            WHERE o.user_id=?
            ORDER BY o.created_at DESC
        """, (user_id,))
        rows = await cur.fetchall()
        return [dict(r) for r in rows]


async def count_orders() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM orders")
        return (await cur.fetchone())[0]
