import sqlite3, os
from config import DB_PATH

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def init():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("CREATE TABLE IF NOT EXISTS users("
                  "user_id INTEGER PRIMARY KEY,"
                  "activated INTEGER DEFAULT 0)")
        # Таблица для промокодов
        c.execute("CREATE TABLE IF NOT EXISTS promos("
                  "code TEXT PRIMARY KEY,"
                  "amount REAL,"
                  "uses_left INTEGER)")

def activate(uid):
    with sqlite3.connect(DB_PATH) as c:
        c.execute("UPDATE users SET activated=1 WHERE user_id=?", (uid,))

# --- ФУНКЦИИ ДЛЯ ПРОМОКОДОВ ---

def create_promo(code, amount, uses):
    with sqlite3.connect(DB_PATH) as c:
        try:
            c.execute("INSERT INTO promos(code, amount, uses_left) VALUES(?,?,?)",
                      (code, amount, uses))
            return True
        except sqlite3.IntegrityError:
            return False # Код уже существует

def use_promo(code):
    with sqlite3.connect(DB_PATH) as c:
        row = c.execute("SELECT amount, uses_left FROM promos WHERE code=?", (code,)).fetchone()
        if not row or row[1] <= 0:
            return None # Код не найден или закончился
        
        amount, uses_left = row
        c.execute("UPDATE promos SET uses_left = uses_left - 1 WHERE code=?", (code,))
        return amount
