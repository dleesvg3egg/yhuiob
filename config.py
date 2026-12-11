import os
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
REVIEWS_CHANNEL_ID = int(os.getenv("REVIEWS_CHANNEL_ID", "0"))
GRAM_MNEMONIC = os.getenv("GRAM_MNEMONIC", "")
TONCONSOLE_API_KEY = os.getenv("TONCONSOLE_API_KEY", "")
FRAGMENT_COOKIES_JSON = os.getenv("FRAGMENT_COOKIES_JSON", "{}")
STARS_PRICE = int(os.getenv("STARS_PRICE", "50"))
GRAM_AMOUNT = float(os.getenv("GRAM_AMOUNT", "0.1"))
DB_PATH = os.getenv("DB_PATH", "data/bot.db")
CRYPTO_PAY_TOKEN = os.getenv("CRYPTO_PAY_TOKEN", "")

# Твой Telegram ID (узнать можно в @userinfobot)
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))