import sqlite3
from typing import Optional, Tuple

DB_NAME = "site.db"

def init_db():
    """Создаёт таблицы, если их нет."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            middle_name TEXT,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def create_user(first_name: str, last_name: str, middle_name: Optional[str], hashed_password: str) -> Optional[Tuple]:
    """Создаёт пользователя и возвращает его данные, либо None при ошибке."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (first_name, last_name, middle_name, password) VALUES (?, ?, ?, ?)",
            (first_name, last_name, middle_name, hashed_password)
        )
        conn.commit()
        user_id = cursor.lastrowid
        
        cursor.execute("SELECT id, first_name, last_name, middle_name, created_at FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        return user
    except Exception as e:
        print(f"DB Error: {e}")
        return None
    finally:
        conn.close()