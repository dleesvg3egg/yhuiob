# -*- coding: utf-8 -*-
"""Интерактивная настройка бота: спрашивает данные и пишет .env"""
import os
import json

def ask(prompt, default=""):
    v = input(prompt).strip()
    return v if v else default

def main():
    print("=== Настройка sutener_gram_bot ===\n")

    token = ask("1) Токен бота из @BotFather: ")
    if not token or ":" not in token:
        print("!! Токен выглядит неправильно. Прервано.")
        return

    ch = ask("2) ID канала отзывов (формат -100...): ")
    if not ch.startswith("-100"):
        print("!! ID канала должен начинаться с -100. Прервано.")
        return

    mnemonic = ask("3) Мнемоника кошелька (12 или 24 слова через пробел): ")
    if len(mnemonic.split()) not in (12, 24):
        print("!! Должно быть 12 или 24 слова. Прервано.")
        return

    api_key = ask("4) API-ключ с tonconsole.com: ")

    print("\n5) Куки Fragment (4 значения из DevTools/Cookie Editor):")
    ssid = ask("   stel_ssid: ")
    dt = ask("   stel_dt: ")
    st = ask("   stel_token: ")
    stt = ask("   stel_ton_token: ")

    cookies = {
        "stel_ssid": ssid,
        "stel_dt": dt,
        "stel_token": st,
        "stel_ton_token": stt,
    }

    price = ask("\n6) Цена в Stars [50]: ", "50")
    amount = ask("\n7) Сколько GRAM отправлять [0.1]: ", "0.1")

    env = f"""BOT_TOKEN={token}
REVIEWS_CHANNEL_ID={ch}
GRAM_MNEMONIC={mnemonic}
TONCONSOLE_API_KEY={api_key}
FRAGMENT_COOKIES_JSON={json.dumps(cookies)}
STARS_PRICE={price}
GRAM_AMOUNT={amount}
DB_PATH=data/bot.db
"""
    with open(".env", "w", encoding="utf-8") as f:
        f.write(env)

    print("\n✅ Готово. Файл .env создан.")
    print("Теперь запусти бота:  python bot.py")

if __name__ == "__main__":
    main()