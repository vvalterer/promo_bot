"""
Модуль базы данных для хранения промокодов.
Использует aiosqlite для асинхронной работы с SQLite.
"""
import os
import aiosqlite
from datetime import datetime
from typing import Optional, Dict, List

DB_PATH = os.getenv("DB_PATH", "data/database.sqlite3")


async def init_db() -> None:
    """Инициализация БД и создание таблиц."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS promo_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                limit_count INTEGER NOT NULL DEFAULT 100,
                used_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        await db.commit()
        
        # Добавляем тестовый промокод, если таблица пуста
        cursor = await db.execute("SELECT COUNT(*) FROM promo_codes")
        count = (await cursor.fetchone())[0]
        if count == 0:
            await db.execute(
                "INSERT INTO promo_codes (code, limit_count, used_count, created_at) VALUES (?, ?, ?, ?)",
                ("KEDR10", 100, 0, datetime.now().isoformat())
            )
            await db.commit()


async def get_promo(code: str) -> Optional[Dict]:
    """Получить информацию о промокоде."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM promo_codes WHERE code = ?", (code.upper(),)
        )
        row = await cursor.fetchone()
        if row:
            return dict(row)
        return None


async def use_promo(code: str) -> bool:
    """
    Использовать промокод. Возвращает True если успешно.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT limit_count, used_count FROM promo_codes WHERE code = ?",
            (code.upper(),)
        )
        row = await cursor.fetchone()
        if not row:
            return False
        
        limit_count, used_count = row
        if used_count >= limit_count:
            return False
        
        await db.execute(
            "UPDATE promo_codes SET used_count = used_count + 1 WHERE code = ?",
            (code.upper(),)
        )
        await db.commit()
        return True


async def add_promo(code: str, limit: int = 100) -> bool:
    """Добавить новый промокод. Возвращает True если успешно."""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO promo_codes (code, limit_count, used_count, created_at) VALUES (?, ?, ?, ?)",
                (code.upper(), limit, 0, datetime.now().isoformat())
            )
            await db.commit()
            return True
    except aiosqlite.IntegrityError:
        return False


async def list_promos() -> List[Dict]:
    """Получить список всех промокодов."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT code, limit_count, used_count FROM promo_codes ORDER BY created_at DESC"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
