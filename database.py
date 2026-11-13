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
                reply TEXT,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
         """)
        await db.commit()


async def save_request(user_id: int, name: str, problem: str, photo_id: str | None) -> int | None:
    """
   Saving request. Back their id(database id).
   photo_id=None, if the user send text.
    """
    try:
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

    except Exception as e:
        #If database gone, print error:
        print(f"Data base error: {e}")
        #return None to let main.py know everything is bad
        return None


async def get_open_requests() -> list[tuple]:
        """Returns the list of opened requests:(id, name, user_id, problem, created_at)."""
        async with (aiosqlite.connect(DB_PATH) as db):
            cursor = await db.execute(""" 
            SELECT id, name, user_id, problem, created_at
            FROM requests
            WHERE status = 'open'
            ORDER BY created_at DESC
            """)
            return await cursor.fetchall()


async def close_request(request_id: int) -> int | None:
        """Closing the request. Returns true, if something closed."""
        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute(
                "SELECT user_id FROM requests WHERE id=? AND status = 'open'",
                (request_id,)
            )
            row = await cursor.fetchone()
            if row is None:
                return None
            await db.execute(
                "Update requests SET status = 'closed' where id = ? AND status = 'open'",
                (request_id,),
             )
            await db.commit()
            return row[0]


async def get_user_requests(user_id: int) -> list[tuple]:
    """The same as get_open_requests, but returns all request of specific user(id,problem,created at,status)."""
    async with (aiosqlite.connect(DB_PATH) as db):
        cursor = await db.execute("""
        SELECT id, problem, status, created_at, reply
        FROM requests
        WHERE user_id = ?
        ORDER BY created_at DESC
        """, (user_id,))
        return await cursor.fetchall()


async def save_ADMIN_reply(request_id: int, reply_text: str) -> bool:
    """Save admin's reply to the database."""
    async with (aiosqlite.connect(DB_PATH) as db):
        cursor = await db.execute(
        "UPDATE requests SET reply = ? WHERE id = ?",
        (reply_text, request_id)
        )
        await db.commit()
        return cursor.rowcount > 0