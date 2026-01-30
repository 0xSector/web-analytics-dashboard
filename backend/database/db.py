import aiosqlite
import sqlite3
from pathlib import Path
from config import DB_PATH

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def init_db() -> None:
    """Synchronously initialize the database (called once at startup)."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.executescript(SCHEMA_PATH.read_text())
    conn.close()


async def get_connection() -> aiosqlite.Connection:
    conn = await aiosqlite.connect(str(DB_PATH))
    conn.row_factory = aiosqlite.Row
    await conn.execute("PRAGMA journal_mode=WAL")
    await conn.execute("PRAGMA foreign_keys=ON")
    return conn


async def execute_query(sql: str, params: tuple = ()) -> list[dict]:
    conn = await get_connection()
    try:
        cursor = await conn.execute(sql, params)
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        await conn.close()


async def execute_insert(sql: str, params: tuple = ()) -> int:
    conn = await get_connection()
    try:
        cursor = await conn.execute(sql, params)
        await conn.commit()
        return cursor.lastrowid
    finally:
        await conn.close()


async def execute_many(sql: str, params_list: list[tuple]) -> int:
    conn = await get_connection()
    try:
        cursor = await conn.executemany(sql, params_list)
        await conn.commit()
        return cursor.rowcount
    finally:
        await conn.close()


async def bulk_insert_mentions(mentions: list[dict], run_id: int) -> int:
    """Insert mentions and their metadata. Returns count of new mentions."""
    conn = await get_connection()
    new_count = 0
    try:
        for m in mentions:
            try:
                cursor = await conn.execute(
                    """INSERT OR IGNORE INTO mentions
                       (collection_run_id, source_type, url, page_title, snippet, author, published_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (run_id, m["source_type"], m["url"], m.get("page_title"),
                     m.get("snippet"), m.get("author"), m.get("published_at")),
                )
                if cursor.rowcount > 0:
                    new_count += 1
                    mention_id = cursor.lastrowid
                    for key, value in m.get("metadata", {}).items():
                        await conn.execute(
                            """INSERT OR REPLACE INTO mention_metadata (mention_id, key, value)
                               VALUES (?, ?, ?)""",
                            (mention_id, key, str(value)),
                        )
            except Exception:
                continue
        await conn.commit()
    finally:
        await conn.close()
    return new_count
