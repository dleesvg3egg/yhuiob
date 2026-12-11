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

# Память для связи: {ID_сообщения_у_тебя: ID_пользователя}
support_messages = {}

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

# --- ПОДДЕРЖКА (ЮЗЕР ПИШЕТ ПЕРВЫМ) ---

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
    
    admin_text = (
        f"🆘 <b>Новое сообщение в поддержку!</b>\n\n"
        f"👤 От: {m.from_user.full_name} ({username})\n"
        f"💬 Текст:\n<blockquote>{m.text}</blockquote>\n\n"
        f"<i>↓ Чтобы ответить, нажми на это сообщение и выбери «Ответить» (Reply) ↓</i>"
    )
    
    try:
        sent_msg = await bot.send_message(ADMIN_ID, admin_text)
        support_messages[sent_msg.message_id] = m.from_user.id
        await m.answer("✅ Сообщение отправлено! Админ скоро ответит.", 
                       reply_markup=main(is_admin=(m.from_user.id == ADMIN_ID)))
    except Exception as e:
        logging.error(f"Ошибка отправки поддержки: {e}")
        await m.answer("⚠️ Не удалось отправить. Попробуй позже.")
    await state.clear()

# --- ПОДДЕРЖКА (АДМИН ОТВЕЧАЕТ) ---

@r.message(F.from_user.id == ADMIN_ID, F.reply_to_message)
async def admin_reply_handler(m: Message):
    if not m.text: return
    replied_msg_id = m.reply_to_message.message_id
    
    if replied_msg_id in support_messages:
        user_id = support_messages[replied_msg_id]
        try:
            # Отправляем ответ юзеру
            await bot.send_message(
                user_id, 
                f"✉️ <b>Ответ от поддержки:</b>\n\n{m.text}\n\n"
                f"<i>↓ Можешь ответить прямо на это сообщение ↓</i>"
            )
            await m.reply("✅ Ответ успешно отправлен пользователю!")
        except Exception as e:
            await m.reply(f"⚠️ Ошибка при отправке: {e}")
    else:
        await m.reply("⚠️ Ответь именно на сообщение с текстом пользователя.")

# --- ПОДДЕРЖКА (ЮЗЕР ОТВЕЧАЕТ АДМИНУ) ---

@r.message(F.from_user.id != ADMIN_ID, F.reply_to_message)
async def user_reply_to_admin(m: Message):
    if not m.text: return
    
    # Проверяем, что юзер отвечает именно на сообщение бота
    if m.reply_to_message.from_user.id == bot.id:
        text_to_check = m.reply_to_message.text or m.reply_to_message.html_text or ""
        
        # Проверяем, что это ответ от поддержки
        if "Ответ от поддержки" in text_to_check:
            username = f"@{m.from_user.username}" if m.from_user.username else "скрыт"
            
            admin_text = (
                f"🆘 <b>Ответ от пользователя!</b>\n\n"
                f"👤 От: {m.from_user.full_name} ({username})\n"
                f"🆔 ID: {m.from_user.id}\n\n"
                f"💬 Текст:\n<blockquote>{m.text}</blockquote>\n\n"
                f"<i>↓ Чтобы ответить, нажми на это сообщение и выбери «Ответить» (Reply) ↓</i>"
            )
            
            try:
                # Пересылаем админу
                sent_msg = await bot.send_message(ADMIN_ID, admin_text)
                # Сохраняем связь
                support_messages[sent_msg.message_id] = m.from_user.id
                # Подтверждаем юзеру
                await m.reply("✅ Ответ отправлен администратору!")
            except Exception as e:
                logging.error(f"Ошибка отправки админу: {e}")

# --- ПОКУПКА ---

@r.callback_query(F.data == "buy")
async def buy(c: CallbackQuery):
    await c.message.answer_invoice(
        title="Активация", description="0.1 GRAM + активация карточки",
        payload=f"act:{c.from_user.id}", provider_token="",
        currency="XTR", prices=[LabeledPrice(label="Активация", amount=STARS_PRICE)]
    )
    await c.answer()

@r.pre_checkout_query()
async def pco(q: PreCheckoutQuery): await q.answer(ok=True)

@r.message(F.successful_payment)
async def paid(m: Message):
    await m.answer("✅ Платёж получен. Отправляю 0.1 GRAM...")
    success = await send_gram(m.from_user.id, GRAM_AMOUNT)
    
    if success:
        db.activate(m.from_user.id)
        await m.answer("🚀 <b>0.1 GRAM успешно отправлено!</b>\nПроверь @CryptoBot. Карточка активирована.\n\nОставь отзыв:", reply_markup=stars())
    else:
        await m.answer("⚠️ Ошибка при отправке.")

# --- ПРОМОКОДЫ (ЮЗЕР) ---

@r.callback_query(F.data == "promo")
async def promo_ask(c: CallbackQuery, state: FSMContext):
    await c.message.edit_text("Отправь мне промокод одним сообщением:")
    await state.set_state(S.promo_input)
    await c.answer()

@r.message(S.promo_input, F.text)
async def promo_activate(m: Message, state: FSMContext):
    code = m.text.strip().upper()
    amount = db.use_promo(code)
    is_adm = (m.from_user.id == ADMIN_ID)
    
    if amount is None:
        await m.answer("❌ Неверный промокод или он уже закончился.", reply_markup=main(is_adm))
        await state.clear()
        return
    
    await m.answer(f"✅ Промокод принят! Отправляю <b>{amount} GRAM</b>...")
    success = await send_gram(m.from_user.id, amount)
    
    if success:
        await m.answer(f"🚀 <b>{amount} GRAM успешно отправлено!</b>", reply_markup=main(is_adm))
    else:
        await m.answer("⚠️ Ошибка при отправке.", reply_markup=main(is_adm))
    await state.clear()

# --- ПРОМОКОДЫ (АДМИНКА) ---

@r.callback_query(F.data == "admin_promo")
async def admin_promo_cb(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID:
        await c.answer("Нет прав", show_alert=True)
        return
    
    await c.message.edit_text("Введи сумму GRAM для промокода (например: 0.5):")
    await state.set_state(S.promo_create_amount)
    await c.answer()

@r.message(S.promo_create_amount, F.text)
async def create_promo_amount(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        amount = float(m.text.replace(",", "."))
        await state.update_data(amount=amount)
        await m.answer("Сколько раз можно активировать этот код? (например: 10):")
        await state.set_state(S.promo_create_uses)
    except ValueError:
        await m.answer("Введи число (например: 0.1).")

@r.message(S.promo_create_uses, F.text)
async def create_promo_uses(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        uses = int(m.text)
        data = await state.get_data()
        amount = data.get("amount")
        
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        if db.create_promo(code, amount, uses):
            await m.answer(f"✅ Промокод создан!\n\nКод: <code>{code}</code>\nСумма: {amount} GRAM\nАктиваций: {uses}\n\nКопируй и раздавай!", reply_markup=main(is_admin=True))
        else:
            await m.answer("⚠️ Не удалось создать (код уже существует).", reply_markup=main(is_admin=True))
        await state.clear()
    except ValueError:
        await m.answer("Введи целое число (например: 5).")

# --- ОТЗЫВЫ ---

@r.callback_query(F.data.startswith("rev:"))
async def rev(c: CallbackQuery, state: FSMContext):
    n = int(c.data.split(":")[1]); await state.update_data(n=n)
    await c.message.edit_text(f"Ты поставил {n} ⭐. Напиши текст отзыва:")
    await state.set_state(S.rev); await c.answer()

@r.message(S.rev, F.text)
async def rev_text(m: Message, state: FSMContext):
    d = await state.get_data(); n = d.get("n", 5)
    un = f"@{m.from_user.username}" if m.from_user.username else "—"
    is_adm = (m.from_user.id == ADMIN_ID)
    try:
        await bot.send_message(REVIEWS_CHANNEL_ID, f"⭐ <b>{n}/5</b>\n<b>{m.from_user.full_name}</b> ({un})\n\n{m.text}")
        await m.answer("✅ Отзыв отправлен в канал. Спасибо!", reply_markup=main(is_adm))
    except Exception:
        await m.answer("⚠️ Не удалось отправить отзыв.", reply_markup=main(is_adm))
    await state.clear()

# --- ВЕБ-СЕРВЕР ДЛЯ RENDER ---

async def web_server():
    app = web.Application()
    app.router.add_get('/', lambda r: web.Response(text="Bot is running"))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 8080)
    await site.start()

async def main_():
    db.init()
    asyncio.create_task(web_server())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main_())
