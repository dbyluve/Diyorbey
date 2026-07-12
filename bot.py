import asyncio
import logging
import os
import sqlite3

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

logging.basicConfig(level=logging.INFO)

# ============================================
# SOZLAMALAR
# ============================================
# Token Railway/hosting "Variables" bo'limidan olinadi.
BOT_TOKEN = os.getenv("BOT_TOKEN")

_admin_ids_raw = os.getenv("ADMIN_IDS", "123456789")
ADMIN_IDS = [int(x.strip()) for x in _admin_ids_raw.split(",") if x.strip()]

CHANNEL_LINK = "https://t.me/math_mentor"
CONTACT_USERNAME = "@mathmentor_1"
TEACHER_NAME = "Oltiboyev Davrbek"
DB_PATH = "bot_database.db"

# Tarif narxlari (o'zingiz xohlagancha o'zgartiring)
COURSE_PRICES = {"1": "199 000 so'm", "2": "349 000 so'm", "3": "549 000 so'm"}
LIVE_PRICES = {"1": "249 000 so'm", "2": "399 000 so'm", "3": "699 000 so'm"}


# ============================================
# 3 TILDAGI MATNLAR (UZ / RU / EN)
# ============================================
TEXTS = {
    "uz": {
        "choose_language": "🌐 Tilni tanlang:",
        "welcome": (
            "Assalomu alaykum! 👋\n\n"
            "<b>Al-Beruniy tayyorlov kursi</b>ga xush kelibsiz!\n"
            "Ustoz: <b>Oltiboyev Davrbek</b> — KHISO maktabi ustozi, "
            "Prezident stipendianti, 6+ yillik tajriba.\n\n"
            "Davom etish uchun ismingiz va familyangizni yozing:"
        ),
        "ask_phone": "Rahmat! Endi telefon raqamingizni yuboring 👇",
        "phone_button": "📞 Raqamni yuborish",
        "ask_level": "Farzandingiz nechanchi sinfda o'qiydi?",
        "registered": "✅ Ro'yxatdan muvaffaqiyatli o'tdingiz!",
        "main_menu": "Quyidagi bo'limlardan birini tanlang 👇",
        "menu_free": "🎁 Tekin darslar",
        "menu_courses": "📚 Kurslar",
        "menu_live": "🔴 Jonli darslar",
        "menu_quiz": "📝 Quiz",
        "menu_contact": "☎️ Aloqa",
        "menu_about": "ℹ️ Biz haqimizda",
        "free_lessons_intro": "🎁 Bepul darslarimiz bilan tanishing:",
        "free_lesson_more": "📚 To'liq kursni ko'rish uchun bosing",
        "courses_intro": "📚 Kurs tariflarini tanlang:",
        "live_intro": "🔴 Jonli dars tariflarini tanlang:",
        "tariff_1": "🥉 Standart",
        "tariff_2": "🥈 Optimal",
        "tariff_3": "🥇 Premium",
        "buy_button": "💳 Sotib olish",
        "register_live": "💳 Ro'yxatdan o'tish",
        "quiz_choose_tariff": "📝 Quiz uchun avval tarifingizni tanlang:",
        "quiz_choose_topic": "Mavzuni tanlang:",
        "quiz_soon": "Bu mavzu bo'yicha savollar tayyorlanmoqda. Tez orada qo'shiladi!",
        "contact_text": (
            "☎️ Aloqa uchun:\n"
            "👤 Ustoz: Oltiboyev Davrbek\n"
            "📩 Telegram: @mathmentor_1\n"
            "📢 Kanal: https://t.me/math_mentor"
        ),
        "about_text": (
            "ℹ️ <b>Al-Beruniy tayyorlov kursi</b>\n\n"
            "5-6-7-8-9 sinf o'quvchilari uchun Al-Beruniy nomidagi maktabga "
            "online tayyorlov kurslari.\n\n"
            "👨‍🏫 Ustoz: Oltiboyev Davrbek\n"
            "🏆 KHISO maktabi ustozi\n"
            "🎓 Prezident stipendianti\n"
            "📈 6+ yillik tajriba"
        ),
        "purchase_notice": (
            "✅ So'rovingiz qabul qilindi!\n\n"
            "Tez orada @mathmentor_1 orqali siz bilan bog'lanamiz "
            "va to'lov bo'yicha yo'riqnoma yuboramiz."
        ),
        "admin_new_order": (
            "🆕 Yangi buyurtma!\n\n"
            "👤 Ism: {name}\n"
            "📱 Tel: {phone}\n"
            "🎓 Sinf: {level}\n"
            "📦 Tanlangan: {item}"
        ),
        "levels": ["5-sinf", "6-sinf", "7-sinf", "8-sinf", "9-sinf"],
    },
    "ru": {
        "choose_language": "🌐 Выберите язык:",
        "welcome": (
            "Ассалому алайкум! 👋\n\n"
            "Добро пожаловать на <b>курс подготовки в школу Аль-Беруни</b>!\n"
            "Преподаватель: <b>Олтибоев Даврбек</b> — учитель школы KHISO, "
            "стипендиат Президента, 6+ лет опыта.\n\n"
            "Для продолжения напишите ваше имя и фамилию:"
        ),
        "ask_phone": "Спасибо! Теперь отправьте ваш номер телефона 👇",
        "phone_button": "📞 Отправить номер",
        "ask_level": "В каком классе учится ваш ребёнок?",
        "registered": "✅ Вы успешно зарегистрированы!",
        "main_menu": "Выберите один из разделов ниже 👇",
        "menu_free": "🎁 Бесплатные уроки",
        "menu_courses": "📚 Курсы",
        "menu_live": "🔴 Живые уроки",
        "menu_quiz": "📝 Квиз",
        "menu_contact": "☎️ Контакты",
        "menu_about": "ℹ️ О нас",
        "free_lessons_intro": "🎁 Ознакомьтесь с бесплатными уроками:",
        "free_lesson_more": "📚 Нажмите, чтобы посмотреть полный курс",
        "courses_intro": "📚 Выберите тариф курса:",
        "live_intro": "🔴 Выберите тариф живых уроков:",
        "tariff_1": "🥉 Стандарт",
        "tariff_2": "🥈 Оптимал",
        "tariff_3": "🥇 Премиум",
        "buy_button": "💳 Купить",
        "register_live": "💳 Зарегистрироваться",
        "quiz_choose_tariff": "📝 Сначала выберите ваш тариф для квиза:",
        "quiz_choose_topic": "Выберите тему:",
        "quiz_soon": "Вопросы по этой теме готовятся. Скоро будут добавлены!",
        "contact_text": (
            "☎️ Для связи:\n"
            "👤 Преподаватель: Олтибоев Даврбек\n"
            "📩 Telegram: @mathmentor_1\n"
            "📢 Канал: https://t.me/math_mentor"
        ),
        "about_text": (
            "ℹ️ <b>Курс подготовки в школу Аль-Беруни</b>\n\n"
            "Онлайн курсы подготовки для учеников 5-6-7-8-9 классов "
            "в школу имени Аль-Беруни.\n\n"
            "👨‍🏫 Преподаватель: Олтибоев Даврбек\n"
            "🏆 Учитель школы KHISO\n"
            "🎓 Стипендиат Президента\n"
            "📈 6+ лет опыта"
        ),
        "purchase_notice": (
            "✅ Ваша заявка принята!\n\n"
            "Скоро мы свяжемся с вами через @mathmentor_1 "
            "и отправим инструкцию по оплате."
        ),
        "admin_new_order": (
            "🆕 Новая заявка!\n\n"
            "👤 Имя: {name}\n"
            "📱 Тел: {phone}\n"
            "🎓 Класс: {level}\n"
            "📦 Выбрано: {item}"
        ),
        "levels": ["5 класс", "6 класс", "7 класс", "8 класс", "9 класс"],
    },
    "en": {
        "choose_language": "🌐 Choose your language:",
        "welcome": (
            "Hello! 👋\n\n"
            "Welcome to the <b>Al-Beruniy Preparation Course</b>!\n"
            "Teacher: <b>Oltiboyev Davrbek</b> — KHISO school teacher, "
            "President's scholarship holder, 6+ years of experience.\n\n"
            "To continue, please enter your full name:"
        ),
        "ask_phone": "Thanks! Now please share your phone number 👇",
        "phone_button": "📞 Share phone number",
        "ask_level": "What grade is your child in?",
        "registered": "✅ You have successfully registered!",
        "main_menu": "Please choose one of the sections below 👇",
        "menu_free": "🎁 Free lessons",
        "menu_courses": "📚 Courses",
        "menu_live": "🔴 Live lessons",
        "menu_quiz": "📝 Quiz",
        "menu_contact": "☎️ Contact",
        "menu_about": "ℹ️ About us",
        "free_lessons_intro": "🎁 Check out our free lessons:",
        "free_lesson_more": "📚 Tap to see the full course",
        "courses_intro": "📚 Choose a course tariff:",
        "live_intro": "🔴 Choose a live lesson tariff:",
        "tariff_1": "🥉 Standard",
        "tariff_2": "🥈 Optimal",
        "tariff_3": "🥇 Premium",
        "buy_button": "💳 Buy now",
        "register_live": "💳 Register",
        "quiz_choose_tariff": "📝 First choose your quiz tariff:",
        "quiz_choose_topic": "Choose a topic:",
        "quiz_soon": "Questions for this topic are being prepared. Coming soon!",
        "contact_text": (
            "☎️ Contact us:\n"
            "👤 Teacher: Oltiboyev Davrbek\n"
            "📩 Telegram: @mathmentor_1\n"
            "📢 Channel: https://t.me/math_mentor"
        ),
        "about_text": (
            "ℹ️ <b>Al-Beruniy Preparation Course</b>\n\n"
            "Online preparation courses for grades 5-6-7-8-9 students "
            "applying to Al-Beruniy school.\n\n"
            "👨‍🏫 Teacher: Oltiboyev Davrbek\n"
            "🏆 KHISO school teacher\n"
            "🎓 President's scholarship holder\n"
            "📈 6+ years of experience"
        ),
        "purchase_notice": (
            "✅ Your request has been received!\n\n"
            "We'll contact you soon via @mathmentor_1 "
            "with payment instructions."
        ),
        "admin_new_order": (
            "🆕 New order!\n\n"
            "👤 Name: {name}\n"
            "📱 Phone: {phone}\n"
            "🎓 Grade: {level}\n"
            "📦 Selected: {item}"
        ),
        "levels": ["Grade 5", "Grade 6", "Grade 7", "Grade 8", "Grade 9"],
    },
}


def t(lang: str, key: str) -> str:
    return TEXTS.get(lang, TEXTS["uz"]).get(key, key)


# ============================================
# MA'LUMOTLAR BAZASI
# ============================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            language TEXT,
            full_name TEXT,
            phone TEXT,
            level TEXT,
            registered INTEGER DEFAULT 0
        )
        """
    )
    conn.commit()
    conn.close()


def set_language(user_id: int, language: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (user_id, language) VALUES (?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET language=excluded.language",
        (user_id, language),
    )
    conn.commit()
    conn.close()


def save_registration(user_id: int, full_name: str, phone: str, level: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET full_name=?, phone=?, level=?, registered=1 WHERE user_id=?",
        (full_name, phone, level, user_id),
    )
    conn.commit()
    conn.close()


def get_user(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id, language, full_name, phone, level, registered "
        "FROM users WHERE user_id=?",
        (user_id,),
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "user_id": row[0],
        "language": row[1],
        "full_name": row[2],
        "phone": row[3],
        "level": row[4],
        "registered": row[5],
    }


def get_language(user_id: int) -> str:
    user = get_user(user_id)
    return user["language"] if user and user["language"] else "uz"


# ============================================
# FSM HOLATLAR
# ============================================
class Registration(StatesGroup):
    choosing_language = State()
    waiting_name = State()
    waiting_phone = State()
    choosing_level = State()


# ============================================
# TUGMALAR (KEYBOARDS)
# ============================================
def language_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz")],
            [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
            [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")],
        ]
    )


def phone_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "phone_button"), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def levels_kb(lang: str) -> ReplyKeyboardMarkup:
    levels = t(lang, "levels")
    rows = [[KeyboardButton(text=lvl)] for lvl in levels]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=True)


def main_menu_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "menu_free")), KeyboardButton(text=t(lang, "menu_courses"))],
            [KeyboardButton(text=t(lang, "menu_live")), KeyboardButton(text=t(lang, "menu_quiz"))],
            [KeyboardButton(text=t(lang, "menu_contact")), KeyboardButton(text=t(lang, "menu_about"))],
        ],
        resize_keyboard=True,
    )


def free_lessons_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎥 1-dars / Урок 1 / Lesson 1", url=CHANNEL_LINK)],
            [InlineKeyboardButton(text="🎥 2-dars / Урок 2 / Lesson 2", url=CHANNEL_LINK)],
            [InlineKeyboardButton(text="🎥 3-dars / Урок 3 / Lesson 3", url=CHANNEL_LINK)],
            [InlineKeyboardButton(text=t(lang, "free_lesson_more"), callback_data="go_courses")],
        ]
    )


def tariffs_kb(lang: str, prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "tariff_1"), callback_data=f"{prefix}_1")],
            [InlineKeyboardButton(text=t(lang, "tariff_2"), callback_data=f"{prefix}_2")],
            [InlineKeyboardButton(text=t(lang, "tariff_3"), callback_data=f"{prefix}_3")],
        ]
    )


def buy_kb(lang: str, callback_data: str, key: str = "buy_button") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t(lang, key), callback_data=callback_data)]]
    )


def quiz_tariffs_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "tariff_1"), callback_data="quiz_tariff_1")],
            [InlineKeyboardButton(text=t(lang, "tariff_2"), callback_data="quiz_tariff_2")],
            [InlineKeyboardButton(text=t(lang, "tariff_3"), callback_data="quiz_tariff_3")],
        ]
    )


def quiz_topics_kb(lang: str, tariff: str) -> InlineKeyboardMarkup:
    topics_count = {"1": 2, "2": 3, "3": 4}.get(tariff, 2)
    topic_names = ["Algebra", "Geometriya", "Tenglamalar", "Masalalar"]
    rows = []
    for i in range(topics_count):
        rows.append(
            [InlineKeyboardButton(text=f"📐 {topic_names[i]}", callback_data=f"quiz_topic_{tariff}_{i}")]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ============================================
# HANDLERLAR
# ============================================
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.set_state(Registration.choosing_language)
    await message.answer(
        "🌐 Tilni tanlang / Выберите язык / Choose language:",
        reply_markup=language_kb(),
    )


@router.callback_query(F.data.startswith("lang_"))
async def process_language(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split("_")[1]
    set_language(callback.from_user.id, lang)
    await state.update_data(lang=lang)
    await state.set_state(Registration.waiting_name)
    await callback.message.edit_text(t(lang, "choose_language") + " ✅")
    await callback.message.answer(t(lang, "welcome"))
    await callback.answer()


@router.message(Registration.waiting_name)
async def process_name(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(full_name=message.text)
    await state.set_state(Registration.waiting_phone)
    await message.answer(t(lang, "ask_phone"), reply_markup=phone_kb(lang))


@router.message(Registration.waiting_phone, F.contact)
async def process_phone(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await state.update_data(phone=message.contact.phone_number)
    await state.set_state(Registration.choosing_level)
    await message.answer(t(lang, "ask_level"), reply_markup=levels_kb(lang))


@router.message(Registration.choosing_level)
async def process_level(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    save_registration(
        user_id=message.from_user.id,
        full_name=data.get("full_name", ""),
        phone=data.get("phone", ""),
        level=message.text,
    )
    await state.clear()
    await message.answer(t(lang, "registered"))
    await message.answer(t(lang, "main_menu"), reply_markup=main_menu_kb(lang))


@router.message(F.text.in_([t(l, "menu_free") for l in ("uz", "ru", "en")]))
async def menu_free(message: Message):
    lang = get_language(message.from_user.id)
    await message.answer(t(lang, "free_lessons_intro"), reply_markup=free_lessons_kb(lang))


@router.message(F.text.in_([t(l, "menu_courses") for l in ("uz", "ru", "en")]))
async def menu_courses(message: Message):
    lang = get_language(message.from_user.id)
    await message.answer(t(lang, "courses_intro"), reply_markup=tariffs_kb(lang, "course"))


@router.message(F.text.in_([t(l, "menu_live") for l in ("uz", "ru", "en")]))
async def menu_live(message: Message):
    lang = get_language(message.from_user.id)
    await message.answer(t(lang, "live_intro"), reply_markup=tariffs_kb(lang, "live"))


@router.message(F.text.in_([t(l, "menu_quiz") for l in ("uz", "ru", "en")]))
async def menu_quiz(message: Message):
    lang = get_language(message.from_user.id)
    await message.answer(t(lang, "quiz_choose_tariff"), reply_markup=quiz_tariffs_kb(lang))


@router.message(F.text.in_([t(l, "menu_contact") for l in ("uz", "ru", "en")]))
async def menu_contact(message: Message):
    lang = get_language(message.from_user.id)
    await message.answer(t(lang, "contact_text"))


@router.message(F.text.in_([t(l, "menu_about") for l in ("uz", "ru", "en")]))
async def menu_about(message: Message):
    lang = get_language(message.from_user.id)
    await message.answer(t(lang, "about_text"))


@router.callback_query(F.data == "go_courses")
async def go_to_courses(callback: CallbackQuery):
    lang = get_language(callback.from_user.id)
    await callback.message.answer(t(lang, "courses_intro"), reply_markup=tariffs_kb(lang, "course"))
    await callback.answer()


@router.callback_query(F.data.startswith("course_"))
async def course_tariff_selected(callback: CallbackQuery):
    lang = get_language(callback.from_user.id)
    tariff_num = callback.data.split("_")[1]
    tariff_name = t(lang, f"tariff_{tariff_num}")
    price = COURSE_PRICES.get(tariff_num, "-")
    text = f"{tariff_name}\n💰 {price}"
    await callback.message.answer(text, reply_markup=buy_kb(lang, f"buy_course_{tariff_num}"))
    await callback.answer()


@router.callback_query(F.data.startswith("live_"))
async def live_tariff_selected(callback: CallbackQuery):
    lang = get_language(callback.from_user.id)
    tariff_num = callback.data.split("_")[1]
    tariff_name = t(lang, f"tariff_{tariff_num}")
    price = LIVE_PRICES.get(tariff_num, "-")
    text = f"{tariff_name}\n💰 {price}"
    await callback.message.answer(
        text, reply_markup=buy_kb(lang, f"buy_live_{tariff_num}", key="register_live")
    )
    await callback.answer()


@router.callback_query(F.data.startswith("buy_"))
async def process_purchase(callback: CallbackQuery, bot: Bot):
    lang = get_language(callback.from_user.id)
    _, item_type, tariff_num = callback.data.split("_")
    item_name = f"{'Kurs' if item_type == 'course' else 'Jonli dars'} - {t(lang, f'tariff_{tariff_num}')}"

    user = get_user(callback.from_user.id) or {}
    admin_text = t(lang, "admin_new_order").format(
        name=user.get("full_name", "-"),
        phone=user.get("phone", "-"),
        level=user.get("level", "-"),
        item=item_name,
    )
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, admin_text)
        except Exception as e:
            logging.warning(f"Adminga xabar yuborilmadi: {e}")

    await callback.message.answer(t(lang, "purchase_notice"))
    await callback.answer()


@router.callback_query(F.data.startswith("quiz_tariff_"))
async def quiz_tariff_selected(callback: CallbackQuery):
    lang = get_language(callback.from_user.id)
    tariff_num = callback.data.split("_")[2]
    await callback.message.answer(
        t(lang, "quiz_choose_topic"), reply_markup=quiz_topics_kb(lang, tariff_num)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("quiz_topic_"))
async def quiz_topic_selected(callback: CallbackQuery):
    lang = get_language(callback.from_user.id)
    await callback.message.answer(t(lang, "quiz_soon"))
    await callback.answer()


# ============================================
# ISHGA TUSHIRISH
# ============================================
async def main():
    init_db()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
