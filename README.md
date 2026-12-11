# sutener_gram_bot — бот «50 звёзд → 0.1 GRAM + активация»

## Запуск
1. `cp .env.example .env` и заполни токены:
   - `BOT_TOKEN` — токен бота из @BotFather
   - `REVIEWS_CHANNEL_ID` — ID канала отзывов (формат -100...)
   - `GRAM_MNEMONIC` — 24 слова кошелька бота
   - `TONCONSOLE_API_KEY` — ключ с tonconsole.com
   - `FRAGMENT_COOKIES_JSON` — куки с fragment.com (из DevTools)
2. Добавь бота админом в канал отзывов.
3. `bash run.sh`

## Что доделать под себя
- `fragment.py` — точный метод активации карточки (username / gift / номер).
- `ton.py` — сверь функцию `send_gram` с актуальным pytonpay.
