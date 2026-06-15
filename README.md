# 🤖 GoodCenter Telegram Bot

Ko'p tilli noutbuk savdo boti — O'zbekcha 🇺🇿 | English 🇬🇧 | Русский 🇷🇺

---

## 📁 Fayl tuzilmasi

```
goodcenter_bot/
├── bot.py           ← Asosiy ishga tushirish fayli
├── config.py        ← Token va Admin ID lar
├── database.py      ← SQLite baza (aiosqlite)
├── handlers.py      ← Barcha handlerlar (FSM, callbacks, messages)
├── keyboards.py     ← Inline va Reply klaviaturalar
├── texts.py         ← Ko'p tillik matnlar (uz/en/ru)
├── requirements.txt ← Kerakli kutubxonalar
└── README.md        ← Ushbu fayl
```

---

## ⚙️ O'rnatish va ishga tushirish

### 1. Virtual muhit yarating (ixtiyoriy, lekin tavsiya etiladi)
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 2. Kutubxonalarni o'rnating
```bash
pip install -r requirements.txt
```

### 3. `config.py` ni sozlang
```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"   # @BotFather dan olingan token
ADMINS = [
    123456789,   # Sizning Telegram ID ingiz
    987654321,   # Brating ID si
]
```

> **Telegram ID ni qanday bilish?**
> @userinfobot ga `/start` yuboring — u sizning ID ingizni ko'rsatadi.

### 4. Botni ishga tushiring
```bash
python bot.py
```

---

## 🔑 Admin funksiyalari

Admin ID botga kirganida Bosh menyuda `🔑 Admin Panel` tugmasi ko'rinadi.

| Amal | Tavsif |
|------|--------|
| ➕ Noutbuk qo'shish | Kategoriya, nom, xarakteristika, narx va rasm |
| 🗑 Noutbukni o'chirish | Noutbuk ID si orqali (bazadan o'chirmaydi, `active=0` qiladi) |
| 📢 Reklama tarqatish | Barcha foydalanuvchilarga xabar yuborish |
| 📊 Statistika | Foydalanuvchilar, buyurtmalar, noutbuklar soni |

---

## 🗂 Kategoriyalar (dastlabki ma'lumotlar)

- 🎮 **Gaming**: Acer Nitro V15
- 💼 **Biznes**: Surface Laptop 4, HP EliteBook, HP OmniBook 7, OmniBook 5, MacBook Air M1, Asus ZenBook 14X, Lenovo Yoga Slim 7 va boshqalar
- 🏢 **Ofis**: HP Laptop, Asus X509JB, Lenovo IdeaPad 3, Surface Go, Asus ExpertBook, Asus VivoBook 15

---

## 🌐 Ko'p tillilik

Bot quyidagi 3 tilda to'liq ishlaydi:
- 🇺🇿 O'zbekcha (standart)
- 🇬🇧 English
- 🇷🇺 Русский

Foydalanuvchi `⚙️ Sozlamalar → 🌐 Tilni o'zgartirish` orqali tilni istalgan vaqt o'zgartira oladi.

---

## 📦 Talablar

- Python 3.11+
- aiogram 3.13+
- aiosqlite 0.20+
