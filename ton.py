import aiohttp
import uuid
from config import CRYPTO_PAY_TOKEN

async def send_gram(user_id: int, amount: float) -> bool:
    """Отправляет GRAM пользователю по его Telegram ID через CryptoBot API."""
    url = "https://pay.crypt.bot/api/transfer"
    headers = {"Crypto-Pay-API-Token": CRYPTO_PAY_TOKEN}
    
    payload = {
        "user_id": user_id,
        "asset": "GRAM",
        "amount": str(amount),
        "spend_id": str(uuid.uuid4()), # Уникальный ID транзакции
        "comment": "Активация кошелька"
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload, headers=headers) as resp:
            data = await resp.json()
            if data.get("ok"):
                return True
            else:
                print("Ошибка CryptoBot:", data)
                return False