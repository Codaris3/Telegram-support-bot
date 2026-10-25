import aiosqlite

DB_PATH = "requests.db"


async def init_db():
    """Create a detabase requests, if it is not created."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                 name TEXT NOT NULL,
                problem TEXT,
                photo_id TEXT,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
         """)
        await db.commit()


async def save_request(user_id: int, name: str, problem: str, photo_id: str | None) -> int:
    """
   Saving request. Back their id(database id).
   photo_id=None, if the user send text.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO requests (user_id, name, problem, photo_id)
            VALUES (?,?,?,?)
            """,
            (user_id, name, problem, photo_id)
        )
        await db.commit()
        return cursor.lastrowid