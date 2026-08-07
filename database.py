import aiosqlite
from datetime import datetime

from config import DB_PATH


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS diary_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                hunger_level TEXT,
                emotion TEXT,
                trigger_situation TEXT,
                body_signal TEXT,
                helpful_action TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                text TEXT NOT NULL
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sos_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                technique_used TEXT
            )
        """)
        await db.commit()


async def add_diary_entry(user_id: int, answers: dict):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO diary_entries
               (user_id, created_at, hunger_level, emotion, trigger_situation, body_signal, helpful_action)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id,
                datetime.now().isoformat(sep=" ", timespec="minutes"),
                answers.get("hunger_level"),
                answers.get("emotion"),
                answers.get("trigger_situation"),
                answers.get("body_signal"),
                answers.get("helpful_action"),
            ),
        )
        await db.commit()


async def get_diary_entries(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """SELECT created_at, hunger_level, emotion, trigger_situation, body_signal, helpful_action
               FROM diary_entries WHERE user_id = ? ORDER BY created_at""",
            (user_id,),
        )
        return await cursor.fetchall()


async def add_note(user_id: int, text: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO notes (user_id, created_at, text) VALUES (?, ?, ?)",
            (user_id, datetime.now().isoformat(sep=" ", timespec="minutes"), text),
        )
        await db.commit()


async def get_notes(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT created_at, text FROM notes WHERE user_id = ? ORDER BY created_at",
            (user_id,),
        )
        return await cursor.fetchall()


async def log_sos_event(user_id: int, technique_used: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO sos_events (user_id, created_at, technique_used) VALUES (?, ?, ?)",
            (user_id, datetime.now().isoformat(sep=" ", timespec="minutes"), technique_used),
        )
        await db.commit()
