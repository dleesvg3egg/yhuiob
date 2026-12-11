from aiogram.utils.keyboard import InlineKeyboardBuilder

def main(is_admin=False):
    b = InlineKeyboardBuilder()
    b.button(text="⭐ Купить активацию — 50 Stars", callback_data="buy")
    b.button(text="🎁 Ввести промокод", callback_data="promo")
    b.button(text="🆘 Поддержка", callback_data="support") # <--- НОВАЯ КНОПКА
    if is_admin:
        b.button(text="👑 Создать промокод (Админ)", callback_data="admin_promo")
    b.button(text="📖 Как это работает", callback_data="how")
    b.adjust(1)
    return b.as_markup()

def cancel():
    b = InlineKeyboardBuilder()
    b.button(text="❌ Отмена", callback_data="cancel_support")
    return b.as_markup()

def stars():
    b = InlineKeyboardBuilder()
    for i in range(1, 6):
        b.button(text="⭐" * i, callback_data=f"rev:{i}")
    b.adjust(5)
    return b.as_markup()
