import sqlite3
from typing import Optional, Tuple, List

DB_NAME = "site.db"

def init_db():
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
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            date_start TEXT NOT NULL,
            date_end TEXT NOT NULL,
            location TEXT NOT NULL,
            category TEXT NOT NULL
        )
    """)
    # Добавляем тестовые события, если таблица пустая
    cursor.execute("SELECT COUNT(*) FROM events")
    if cursor.fetchone()[0] == 0:
        events_data = [
            ("Санкт-Петербургский научный форум", "Главное научное событие года", "2026-12-12", "2026-12-14", "КВЦ «Экспофорум»", "Форум"),
            ("Конференция по искусственному интеллекту", "AI и будущее науки", "2026-12-17", "2026-12-17", "ITMO High Park", "Конференция"),
            ("Молодёжный форум «Наука. Технологии. Инновации»", "Форум для молодых учёных", "2026-12-20", "2026-12-21", "СПбПУ", "Форум"),
            ("Хакатон «Технологии будущего»", "48 часов кодинга", "2026-12-24", "2026-12-24", "Лофт «Циферблат»", "Хакатон")
        ]
        cursor.executemany(
            "INSERT INTO events (title, description, date_start, date_end, location, category) VALUES (?, ?, ?, ?, ?, ?)",
            events_data
        )
    conn.commit()
    conn.close()

def create_user(first_name: str, last_name: str, middle_name: Optional[str], hashed_password: str) -> Optional[Tuple]:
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

def get_all_events() -> List[Tuple]:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, date_start, date_end, location, category FROM events ORDER BY date_start")
    events = cursor.fetchall()
    conn.close()
    return events