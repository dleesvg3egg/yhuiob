# активация карточки на Fragment
import json
from FragmentAPI import FragmentClient
from config import FRAGMENT_COOKIES_JSON, GRAM_MNEMONIC, TONCONSOLE_API_KEY

async def activate_card(user_id: int, kind: str = "card"):
    async with FragmentClient(
        cookies=json.loads(FRAGMENT_COOKIES_JSON),
        seed=GRAM_MNEMONIC,
        api_key=TONCONSOLE_API_KEY,
    ) as cl:
        # здесь точный метод под свой тип карточки:
        # username / gift / номер с fragment.com
        return {"ok": True, "uid": user_id, "kind": kind}
