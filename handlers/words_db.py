import aiosqlite
import storage

DB_PATH = "bot_data.db"

async def init_words_table():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS dictionary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                transcription TEXT,
                definition TEXT,
                is_used INTEGER DEFAULT 0
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS current_day_word (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                word TEXT,
                transcription TEXT,
                definition TEXT
            )
        ''')
        await db.commit()
    
    await seed_words()

async def seed_words():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM dictionary") as cursor:
            count = await cursor.fetchone()
            if count[0] > 0:
                return

        for item in storage.words_db:
            await db.execute(
                "INSERT INTO dictionary (word, transcription, definition) VALUES (?, ?, ?)",
                (item['word'], item['transcription'], item['definition'])
            )
        await db.commit()

async def get_today_word():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT word, transcription, definition FROM current_day_word WHERE id = 1") as cursor:
            row = await cursor.fetchone()
            if row:
                return {"word": row[0], "transcription": row[1], "definition": row[2]}
            return None
        
async def get_next_unused_word():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id, word, transcription, definition FROM dictionary WHERE is_used = 0 LIMIT 1"
        ) as cursor:
            row = await cursor.fetchone()
            
            if row:
                word_id, word, transcription, definition = row
                
                await db.execute("DELETE FROM current_day_word")
                await db.execute(
                    "INSERT INTO current_day_word (id, word, transcription, definition) VALUES (1, ?, ?, ?)",
                    (word, transcription, definition)
                )
                
                await db.execute("UPDATE dictionary SET is_used = 1 WHERE id = ?", (word_id,))
                await db.commit()
                
                return {"word": word, "transcription": transcription, "definition": definition}
            
            return None