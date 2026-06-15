import logging
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMINS
from texts import t
from keyboards import (
    main_menu, lang_keyboard, categories_keyboard,
    laptops_keyboard, laptop_detail_keyboard,
    settings_keyboard, admin_keyboard, admin_categories_keyboard,
    cancel_keyboard
)
import database as db

logger = logging.getLogger(__name__)
router = Router()


# ══════════════════════════════════════════════════════
#  FSM States
# ══════════════════════════════════════════════════════

class OrderStates(StatesGroup):
    waiting_name    = State()
    waiting_phone   = State()
    waiting_address = State()


class FeedbackState(StatesGroup):
    waiting_text = State()


class AdminAddLaptop(StatesGroup):
    waiting_category = State()
    waiting_name     = State()
    waiting_specs    = State()
    waiting_price    = State()
    waiting_photo    = State()


class AdminDeleteLaptop(StatesGroup):
    waiting_id = State()


class AdminBroadcast(StatesGroup):
    waiting_text = State()


# ══════════════════════════════════════════════════════
#  Helpers
# ══════════════════════════════════════════════════════

async def get_lang(user_id: int) -> str:
    return await db.get_user_lang(user_id)


async def send_main_menu(message: Message, lang: str):
    await message.answer(
        t("main_menu", lang),
        reply_markup=main_menu(lang, message.from_user.id)
    )


# ══════════════════════════════════════════════════════
#  /start
# ══════════════════════════════════════════════════════

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    await db.upsert_user(user.id, user.username or "", user.full_name or "")
    lang = await get_lang(user.id)

    # Yangi foydalanuvchiga til tanlash
    existing = await db.get_user_lang(user.id)
    if not existing or existing == "uz":
        await message.answer(t("choose_language", "uz"), reply_markup=lang_keyboard())
    else:
        await message.answer(
            t("welcome", lang, name=user.first_name),
            reply_markup=main_menu(lang, user.id),
            parse_mode="HTML"
        )


# ══════════════════════════════════════════════════════
#  Til tanlash callback
# ══════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("lang_"))
async def cb_set_lang(call: CallbackQuery):
    lang = call.data.split("_")[1]
    await db.set_user_lang(call.from_user.id, lang)
    await call.message.delete()
    await call.message.answer(t("language_set", lang))
    await call.message.answer(
        t("welcome", lang, name=call.from_user.first_name),
        reply_markup=main_menu(lang, call.from_user.id),
        parse_mode="HTML"
    )
    await call.answer()


@router.callback_query(F.data == "change_lang")
async def cb_change_lang(call: CallbackQuery):
    lang = await get_lang(call.from_user.id)
    await call.message.edit_text(t("choose_language", lang), reply_markup=lang_keyboard())
    await call.answer()


# ══════════════════════════════════════════════════════
#  Bosh sahifaga qaytish
# ══════════════════════════════════════════════════════

@router.callback_query(F.data == "go_home")
async def cb_go_home(call: CallbackQuery, state: FSMContext):
    await state.clear()
    lang = await get_lang(call.from_user.id)
    await call.message.delete()
    await call.message.answer(
        t("main_menu", lang),
        reply_markup=main_menu(lang, call.from_user.id)
    )
    await call.answer()


# ══════════════════════════════════════════════════════
#  🛍 Buyurtma berish
# ══════════════════════════════════════════════════════

@router.message(F.text.in_(["🛍 Buyurtma berish", "🛍 Place Order", "🛍 Сделать заказ"]))
async def msg_order(message: Message):
    lang = await get_lang(message.from_user.id)
    await message.answer(t("choose_category", lang), reply_markup=categories_keyboard(lang))


@router.callback_query(F.data == "go_categories")
async def cb_go_categories(call: CallbackQuery):
    lang = await get_lang(call.from_user.id)
    await call.message.edit_text(t("choose_category", lang), reply_markup=categories_keyboard(lang))
    await call.answer()


@router.callback_query(F.data.in_(["cat_gaming", "cat_business", "cat_office"]))
async def cb_category(call: CallbackQuery):
    lang = await get_lang(call.from_user.id)
    category = call.data.split("_", 1)[1]
    laptops = await db.get_laptops_by_category(category)

    if not laptops:
        await call.answer(t("no_products", lang), show_alert=True)
        return

    await call.message.edit_text(
        t(f"cat_{category}", lang),
        reply_markup=laptops_keyboard(laptops, lang)
    )
    await call.answer()


@router.callback_query(F.data.startswith("laptop_"))
async def cb_laptop_detail(call: CallbackQuery):
    lang = await get_lang(call.from_user.id)
    laptop_id = int(call.data.split("_")[1])
    laptop = await db.get_laptop_by_id(laptop_id)

    if not laptop:
        await call.answer("Topilmadi!", show_alert=True)
        return

    price = laptop["price"] if laptop["price"] else t("price_not_set", lang)
    text = (
        f"💻 <b>{laptop['name']}</b>\n\n"
        f"⚙️ <i>{laptop['specs']}</i>\n\n"
        f"💰 <b>{price}</b> ✅"
    )

    kb = laptop_detail_keyboard(laptop_id, lang, laptop["category"])

    if laptop.get("photo_id"):
        await call.message.delete()
        await call.message.answer_photo(
            photo=laptop["photo_id"],
            caption=text,
            reply_markup=kb,
            parse_mode="HTML"
        )
    else:
        await call.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

    await call.answer()


# ══════════════════════════════════════════════════════
#  🛒 Sotib olish – buyurtma jarayoni
# ══════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("buy_"))
async def cb_buy(call: CallbackQuery, state: FSMContext):
    lang = await get_lang(call.from_user.id)
    laptop_id = int(call.data.split("_")[1])
    await state.update_data(laptop_id=laptop_id, lang=lang)
    await state.set_state(OrderStates.waiting_name)
    await call.message.answer(t("order_ask_name", lang), reply_markup=cancel_keyboard(lang))
    await call.answer()


@router.message(OrderStates.waiting_name)
async def order_name(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    if message.text in [t("btn_cancel", l) for l in ("uz", "en", "ru")]:
        await state.clear()
        await send_main_menu(message, lang)
        return

    await state.update_data(cust_name=message.text)
    await state.set_state(OrderStates.waiting_phone)
    await message.answer(t("order_ask_phone", lang))


@router.message(OrderStates.waiting_phone)
async def order_phone(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    if message.text in [t("btn_cancel", l) for l in ("uz", "en", "ru")]:
        await state.clear()
        await send_main_menu(message, lang)
        return

    await state.update_data(phone=message.text)
    await state.set_state(OrderStates.waiting_address)
    await message.answer(t("order_ask_address", lang))


@router.message(OrderStates.waiting_address)
async def order_address(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    if message.text in [t("btn_cancel", l) for l in ("uz", "en", "ru")]:
        await state.clear()
        await send_main_menu(message, lang)
        return

    cust_name  = data["cust_name"]
    phone      = data["phone"]
    address    = message.text
    laptop_id  = data["laptop_id"]

    laptop = await db.get_laptop_by_id(laptop_id)
    laptop_name  = laptop["name"] if laptop else "?"
    laptop_price = laptop["price"] if laptop and laptop["price"] else t("price_not_set", lang)

    await db.create_order(message.from_user.id, laptop_id, cust_name, phone, address)

    await message.answer(
        t("order_confirm", lang,
          name=cust_name, phone=phone, address=address,
          laptop=laptop_name, price=laptop_price),
        reply_markup=main_menu(lang, message.from_user.id),
        parse_mode="HTML"
    )

    # Adminlarga xabar
    for admin_id in ADMINS:
        try:
            await bot.send_message(
                admin_id,
                t("admin_new_order", "uz",
                  name=cust_name, phone=phone, address=address,
                  laptop=laptop_name, price=laptop_price,
                  user_id=message.from_user.id),
                parse_mode="HTML"
            )
        except Exception:
            pass

    await state.clear()


# ══════════════════════════════════════════════════════
#  📦 Buyurtmalarim
# ══════════════════════════════════════════════════════

@router.message(F.text.in_(["📦 Buyurtmalarim", "📦 My Orders", "📦 Мои заказы"]))
async def msg_my_orders(message: Message):
    lang = await get_lang(message.from_user.id)
    orders = await db.get_user_orders(message.from_user.id)

    if not orders:
        await message.answer(t("no_orders", lang))
        return

    text = t("order_history_title", lang) + "\n\n"
    for i, o in enumerate(orders, 1):
        price = o["laptop_price"] or t("price_not_set", lang)
        text += (
            f"<b>#{i}</b> 💻 {o['laptop_name']}\n"
            f"   💰 {price}\n"
            f"   📅 {o['created_at'][:10]}\n"
            f"   📌 {o['status']}\n\n"
        )

    await message.answer(text, parse_mode="HTML")


# ══════════════════════════════════════════════════════
#  ⚙️ Sozlamalar
# ══════════════════════════════════════════════════════

@router.message(F.text.in_(["⚙️ Sozlamalar", "⚙️ Settings", "⚙️ Настройки"]))
async def msg_settings(message: Message):
    lang = await get_lang(message.from_user.id)
    await message.answer(t("settings_menu", lang), reply_markup=settings_keyboard(lang), parse_mode="HTML")


# ══════════════════════════════════════════════════════
#  ✍️ Fikr qoldirish
# ══════════════════════════════════════════════════════

@router.message(F.text.in_(["✍️ Fikr qoldirish", "✍️ Leave Feedback", "✍️ Оставить отзыв"]))
async def msg_feedback(message: Message, state: FSMContext):
    lang = await get_lang(message.from_user.id)
    await state.set_state(FeedbackState.waiting_text)
    await message.answer(t("feedback_ask", lang), reply_markup=cancel_keyboard(lang))


@router.message(FeedbackState.waiting_text)
async def feedback_text(message: Message, state: FSMContext, bot: Bot):
    lang = await get_lang(message.from_user.id)

    if message.text in [t("btn_cancel", l) for l in ("uz", "en", "ru")]:
        await state.clear()
        await send_main_menu(message, lang)
        return

    for admin_id in ADMINS:
        try:
            await bot.send_message(
                admin_id,
                t("admin_feedback", "uz",
                  user_id=message.from_user.id,
                  name=message.from_user.full_name,
                  text=message.text),
                parse_mode="HTML"
            )
        except Exception:
            pass

    await message.answer(t("feedback_sent", lang), reply_markup=main_menu(lang, message.from_user.id))
    await state.clear()


# ══════════════════════════════════════════════════════
#  ℹ️ Biz haqimizda
# ══════════════════════════════════════════════════════

@router.message(F.text.in_(["ℹ️ Biz haqimizda", "ℹ️ About Us", "ℹ️ О нас"]))
async def msg_about(message: Message):
    lang = await get_lang(message.from_user.id)
    await message.answer(t("about", lang), parse_mode="HTML")


# ══════════════════════════════════════════════════════
#  🔑 Admin Panel
# ══════════════════════════════════════════════════════

@router.message(F.text.in_(["🔑 Admin Panel", "🔑 Админ панель"]))
async def msg_admin(message: Message):
    lang = await get_lang(message.from_user.id)
    if message.from_user.id not in ADMINS:
        await message.answer(t("not_admin", lang))
        return
    await message.answer(t("admin_panel", lang), reply_markup=admin_keyboard(lang), parse_mode="HTML")


@router.callback_query(F.data == "go_admin")
async def cb_go_admin(call: CallbackQuery):
    lang = await get_lang(call.from_user.id)
    if call.from_user.id not in ADMINS:
        await call.answer(t("not_admin", lang), show_alert=True)
        return
    await call.message.edit_text(t("admin_panel", lang), reply_markup=admin_keyboard(lang), parse_mode="HTML")
    await call.answer()


# ── Admin: statistika ─────────────────────────────────

@router.callback_query(F.data == "admin_stats")
async def cb_admin_stats(call: CallbackQuery):
    lang = await get_lang(call.from_user.id)
    if call.from_user.id not in ADMINS:
        await call.answer(t("not_admin", lang), show_alert=True)
        return

    users   = await db.count_users()
    orders  = await db.count_orders()
    laptops = await db.count_laptops()

    await call.message.edit_text(
        t("stats", lang, users=users, orders=orders, laptops=laptops),
        reply_markup=admin_keyboard(lang),
        parse_mode="HTML"
    )
    await call.answer()


# ── Admin: noutbuk qo'shish ───────────────────────────

@router.callback_query(F.data == "admin_add")
async def cb_admin_add(call: CallbackQuery, state: FSMContext):
    lang = await get_lang(call.from_user.id)
    if call.from_user.id not in ADMINS:
        await call.answer(t("not_admin", lang), show_alert=True)
        return
    await state.set_state(AdminAddLaptop.waiting_category)
    await call.message.edit_text(t("add_ask_cat", lang), reply_markup=admin_categories_keyboard(lang))
    await call.answer()


@router.callback_query(F.data.startswith("acat_"))
async def cb_admin_select_cat(call: CallbackQuery, state: FSMContext):
    lang = await get_lang(call.from_user.id)
    category = call.data.split("_", 1)[1]
    await state.update_data(category=category, lang=lang)
    await state.set_state(AdminAddLaptop.waiting_name)
    await call.message.edit_text(t("add_ask_name", lang))
    await call.answer()


@router.message(AdminAddLaptop.waiting_name)
async def admin_add_name(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(laptop_name=message.text)
    await state.set_state(AdminAddLaptop.waiting_specs)
    await message.answer(t("add_ask_spec", lang))


@router.message(AdminAddLaptop.waiting_specs)
async def admin_add_specs(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(specs=message.text)
    await state.set_state(AdminAddLaptop.waiting_price)
    await message.answer(t("add_ask_price", lang))


@router.message(AdminAddLaptop.waiting_price)
async def admin_add_price(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    price = message.text if message.text.lower() not in ("yo'q", "none", "-", "") else None
    await state.update_data(price=price)
    await state.set_state(AdminAddLaptop.waiting_photo)
    await message.answer(t("add_ask_photo", lang))


@router.message(AdminAddLaptop.waiting_photo)
async def admin_add_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    photo_id = None
    if message.photo:
        photo_id = message.photo[-1].file_id
    # /skip yoki rasm bo'lmasa ham o'tadi

    await db.add_laptop(
        category=data["category"],
        name=data["laptop_name"],
        specs=data["specs"],
        price=data.get("price"),
        photo_id=photo_id
    )

    await message.answer(
        t("add_success", lang),
        reply_markup=main_menu(lang, message.from_user.id)
    )
    await state.clear()


@router.message(Command("skip"), AdminAddLaptop.waiting_photo)
async def admin_add_skip_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    await db.add_laptop(
        category=data["category"],
        name=data["laptop_name"],
        specs=data["specs"],
        price=data.get("price"),
        photo_id=None
    )

    await message.answer(
        t("add_success", lang),
        reply_markup=main_menu(lang, message.from_user.id)
    )
    await state.clear()


# ── Admin: noutbuk o'chirish ──────────────────────────

@router.callback_query(F.data == "admin_del")
async def cb_admin_del(call: CallbackQuery, state: FSMContext):
    lang = await get_lang(call.from_user.id)
    if call.from_user.id not in ADMINS:
        await call.answer(t("not_admin", lang), show_alert=True)
        return
    await state.set_state(AdminDeleteLaptop.waiting_id)
    await call.message.edit_text(t("del_ask_id", lang))
    await call.answer()


@router.message(AdminDeleteLaptop.waiting_id)
async def admin_del_laptop(message: Message, state: FSMContext):
    lang = await get_lang(message.from_user.id)
    try:
        laptop_id = int(message.text.strip())
    except ValueError:
        await message.answer(t("del_not_found", lang))
        return

    deleted = await db.delete_laptop(laptop_id)
    if deleted:
        await message.answer(t("del_success", lang), reply_markup=main_menu(lang, message.from_user.id))
    else:
        await message.answer(t("del_not_found", lang))

    await state.clear()


# ── Admin: broadcast ──────────────────────────────────

@router.callback_query(F.data == "admin_broadcast")
async def cb_admin_broadcast(call: CallbackQuery, state: FSMContext):
    lang = await get_lang(call.from_user.id)
    if call.from_user.id not in ADMINS:
        await call.answer(t("not_admin", lang), show_alert=True)
        return
    await state.set_state(AdminBroadcast.waiting_text)
    await call.message.edit_text(t("broadcast_ask", lang))
    await call.answer()


@router.message(AdminBroadcast.waiting_text)
async def admin_broadcast_send(message: Message, state: FSMContext, bot: Bot):
    lang = await get_lang(message.from_user.id)
    user_ids = await db.get_all_user_ids()
    count = 0

    for uid in user_ids:
        try:
            await bot.send_message(uid, f"📢 <b>GoodCenter:</b>\n\n{message.text}", parse_mode="HTML")
            count += 1
        except Exception:
            pass

    await message.answer(
        t("broadcast_done", lang, count=count),
        reply_markup=main_menu(lang, message.from_user.id)
    )
    await state.clear()

# handlers.py faylining oxiriga quyidagini qo'shing yoki o'rnating:

@router.message(OrderStates.waiting_address)
async def order_address(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    lang = data.get("lang", "uz")

    if message.text in [t("btn_cancel", l) for l in ("uz", "en", "ru")]:
        await state.clear()
        await send_main_menu(message, lang)
        return

    cust_name = data["cust_name"]
    phone = data["phone"]
    address = message.text
    laptop_id = data["laptop_id"]

    laptop = await db.get_laptop_by_id(laptop_id)
    laptop_name = laptop["name"] if laptop else "?"
    laptop_price = laptop["price"] if laptop and laptop["price"] else t("price_not_set", lang)

    await db.create_order(message.from_user.id, laptop_id, cust_name, phone, address)

    # 1. Tugmani yaratamiz
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ O'chirish", callback_data=f"del_{message.from_user.id}")]
    ])

    await message.answer(
        t("order_confirm", lang, name=cust_name, phone=phone, address=address,
          laptop=laptop_name, price=laptop_price),
        reply_markup=main_menu(lang, message.from_user.id),
        parse_mode="HTML"
    )

    # 2. Adminlarga yuborish (tugma bilan)
    for admin_id in ADMINS:
        try:
            await bot.send_message(
                admin_id,
                t("admin_new_order", "uz",
                  name=cust_name, phone=phone, address=address,
                  laptop=laptop_name, price=laptop_price,
                  user_id=message.from_user.id),
                parse_mode="HTML",
                reply_markup=kb
            )
        except Exception:
            pass
    await state.clear()

# 3. O'chirish tugmasi uchun handler
@router.callback_query(F.data.startswith("del_"))
async def cb_delete_order(call: CallbackQuery):
    await call.message.edit_text("❌ Buyurtma o'chirildi.")
    await call.answer("Buyurtma o'chirildi!", show_alert=True)
