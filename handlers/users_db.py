import aiosqlite

DB_PATH = "bot_data.db"

async def init_users_table():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                is_subscribed INTEGER DEFAULT 0
            )
        ''')
        await db.commit()

async def upsert_user(user_id: int, subscribed: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO users (user_id, is_subscribed) VALUES (?, ?)",
            (user_id, subscribed)
        )
        await db.commit()

async def get_active_subscribers():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE is_subscribed = 1") as cursor:
            rows = await cursor.fetchall()
            return [row[0] for row in rows]