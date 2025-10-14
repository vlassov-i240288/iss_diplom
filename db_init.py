import sqlite3
import os
from password_utils import hash_password
from config import USERS_DB

# ----------------- Инициализация БД пользователей -----------------
def init_users_db():
    print("Users DB path:", os.path.abspath(USERS_DB))
    conn = sqlite3.connect(USERS_DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)
    # Добавляем дефолтных пользователей (если не существует)
    try:
        c.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      ("admin", hash_password("admin"), "admin"))
        c.execute("SELECT COUNT(*) FROM users WHERE username='user'")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      ("user", hash_password("user"), "user"))
    except sqlite3.IntegrityError:
        pass
    conn.commit()
    conn.close()