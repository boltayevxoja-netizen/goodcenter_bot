from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from texts import t
from config import ADMINS


# ══════════════════════════════════════════════════════
#  Bosh menyu
# ══════════════════════════════════════════════════════

def main_menu(lang: str, user_id: int) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=t("btn_order", lang)), KeyboardButton(text=t("btn_my_orders", lang))],
        [KeyboardButton(text=t("btn_feedback", lang)), KeyboardButton(text=t("btn_about", lang))],
        [KeyboardButton(text=t("btn_settings", lang))],
    ]
    if user_id in ADMINS:
        rows.append([KeyboardButton(text=t("btn_admin", lang))])

    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


# ══════════════════════════════════════════════════════
#  Til tanlash
# ══════════════════════════════════════════════════════

def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇬🇧 English",   callback_data="lang_en"),
            InlineKeyboardButton(text="🇷🇺 Русский",   callback_data="lang_ru"),
        ]
    ])


# ══════════════════════════════════════════════════════
#  Kategoriyalar
# ══════════════════════════════════════════════════════

def categories_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("cat_gaming",   lang), callback_data="cat_gaming")],
        [InlineKeyboardButton(text=t("cat_business", lang), callback_data="cat_business")],
        [InlineKeyboardButton(text=t("cat_office",   lang), callback_data="cat_office")],
        [InlineKeyboardButton(text=t("btn_home",     lang), callback_data="go_home")],
    ])


# ══════════════════════════════════════════════════════
#  Noutbuk ro'yxati
# ══════════════════════════════════════════════════════

def laptops_keyboard(laptops: list[dict], lang: str) -> InlineKeyboardMarkup:
    buttons = []
    for lp in laptops:
        price = lp["price"] if lp["price"] else t("price_not_set", lang)
        label = f"💻 {lp['name']} — {price}"
        buttons.append([InlineKeyboardButton(text=label, callback_data=f"laptop_{lp['id']}")])

    buttons.append([
        InlineKeyboardButton(text=t("btn_back", lang), callback_data="go_categories"),
        InlineKeyboardButton(text=t("btn_home", lang), callback_data="go_home"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ══════════════════════════════════════════════════════
#  Noutbuk kartasi
# ══════════════════════════════════════════════════════

def laptop_detail_keyboard(laptop_id: int, lang: str, cat: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_buy", lang), callback_data=f"buy_{laptop_id}")],
        [
            InlineKeyboardButton(text=t("btn_back", lang), callback_data=f"cat_{cat}"),
            InlineKeyboardButton(text=t("btn_home", lang), callback_data="go_home"),
        ],
    ])


# ══════════════════════════════════════════════════════
#  Sozlamalar
# ══════════════════════════════════════════════════════

def settings_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_change_lang", lang), callback_data="change_lang")],
        [InlineKeyboardButton(text=t("btn_home", lang), callback_data="go_home")],
    ])


# ══════════════════════════════════════════════════════
#  Admin panel
# ══════════════════════════════════════════════════════

def admin_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("btn_add_laptop",  lang), callback_data="admin_add")],
        [InlineKeyboardButton(text=t("btn_del_laptop",  lang), callback_data="admin_del")],
        [InlineKeyboardButton(text=t("btn_broadcast",   lang), callback_data="admin_broadcast")],
        [InlineKeyboardButton(text=t("btn_stats",       lang), callback_data="admin_stats")],
        [InlineKeyboardButton(text=t("btn_home",        lang), callback_data="go_home")],
    ])


def admin_categories_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("cat_gaming",   lang), callback_data="acat_gaming")],
        [InlineKeyboardButton(text=t("cat_business", lang), callback_data="acat_business")],
        [InlineKeyboardButton(text=t("cat_office",   lang), callback_data="acat_office")],
        [InlineKeyboardButton(text=t("btn_back",     lang), callback_data="go_admin")],
    ])


def cancel_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t("btn_cancel", lang))]],
        resize_keyboard=True
    )
