import asyncio, logging, random, string
from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiohttp import web

from config import BOT_TOKEN, REVIEWS_CHANNEL_ID, STARS_PRICE, GRAM_AMOUNT, ADMIN_ID
from kb import main, stars, cancel
import db
from ton import send_gram

logging.basicConfig(level=logging.INFO)
bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
r = Router(); dp.include_router(r)

class S(StatesGroup):
    rev = State()
    promo_input = State()
    promo_create_amount = State()
    promo_create_uses = State()
    support = State()

# --- МЕНЮ ---

@r.message(CommandStart())
async def start(m: Message, state: FSMContext):
    await state.clear()
    is_adm = (m.from_user.id == ADMIN_ID)
    await m.answer("<b>Привет!</b>\n50 ⭐ → 0.1 GRAM + активация карточки.\nИли активируй промокод!",
                   reply_markup=main(is_admin=is_adm))

@r.callback_query(F.data == "how")
async def how(c: CallbackQuery):
    is_adm = (c.from_user.id == ADMIN_ID)
    await c.message.edit_text(
        "<b>Как это работает</b>\n"
        "1. Платишь 50 Stars или вводишь промокод\n"
        "2. Бот моментально отправляет GRAM\n"
        "3. Кошелёк активирован", reply_markup=main(is_admin=is_adm))
    await c.answer()

# --- ПОДДЕРЖКА (ЮЗЕР) ---

@r.callback_query(F.data == "support")
async def support_start(c: CallbackQuery, state: FSMContext):
    await c.message.edit_text(
        "✍️ Напиши свой вопрос одним сообщением. Мы ответим тебе прямо здесь.",
        reply_markup=cancel()
    )
    await state.set_state(S.support)
    await c.answer()

@r.callback_query(F.data == "cancel_support")
async def support_cancel(c: CallbackQuery, state: FSMContext):
    await state.clear()
    is_adm = (c.from_user.id == ADMIN_ID)
    await c.message.edit_text("Отменено. Чем ещё могу помочь?", reply_markup=main(is_admin=is_adm))
    await c.answer()

@r.message(S.support, F.text)
async def support_send(m: Message, state: FSMContext):
    username = f"@{m.from_user.username}" if m.from_user.username else "скрыт"
    # Убрал HTML-теги вокруг ID, чтобы он не терялся при ответе
    admin_text = (
        f"🆘 <b>Новое сообщение в поддержку!</b>\n\n"
        f"👤 От: {m.from_user.full_name} ({username})\n"
        f"🆔 ID: {m.from_user.id}\n\n"
        f"💬 Текст:\n{m.text}\n\n"
        f"<i>↓ Чтобы ответить, нажми на это сообщение и выбери «Ответить» (Reply) ↓</i>"
    )
    
    try:
        await bot.send_message(ADMIN_ID, admin_text)
        await m.answer("✅ Сообщение отправлено! Админ скоро ответит.", 
                       reply_markup=main(is_admin=(m.from_user.id == ADMIN_ID)))
    except Exception as e:
        logging.error(f"Ошибка отправки поддержки: {e}")
        await m.answer("⚠️ Не удалось отправить. Попробуй позже.")
    
    await state.clear()

# --- ПОДДЕРЖКА (ОТВЕТ АДМИНА) ---

@r.message(F.from_user.id == ADMIN_ID, F.reply_to_message)
async def admin_reply_handler(m: Message):
    # Если ответ не текстовый — молчим
    if not m.text:
        return

    reply_text = m.reply_to_message.text or ""
    
    # Ищем строку "ID: 12345678" в тексте сообщения
    if "🆔 ID: " in reply_text:
        try:
            # Вытаскиваем только цифры после "ID: "
            start_idx = reply_text.find("🆔 ID: ") + len("🆔 ID: ")
            end_idx = reply_text.find("\n", start_idx)
            if end_idx == -1:
                end_idx = len(reply_text)
            
            user_id_str = reply_text[start_idx:end_idx].strip()
            user_id = int(user_id_str)
            
            # Пересылаем ответ пользователю
            await bot.send_message(
                user_id, 
                f"✉️ <b>Ответ от поддержки:</b>\n\n{m.text}"
            )
            # Подтверждаем тебе
            await m.reply("✅ Ответ успешно отправлен пользователю!")
        except Exception as e:
            logging.error(f"Ошибка отправки ответа: {e}")
            await m.reply(f"⚠️ Ошибка при отправке: {e}")
