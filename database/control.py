import aiosqlite,json

async def init():
    global conn
    conn = await aiosqlite.connect("bot.db")
    await conn.execute("CREATE TABLE IF NOT EXISTS store (key TEXT PRIMARY KEY, value TEXT)")
    await conn.commit()

class db:

    @staticmethod
    async def set(key, value):
        await conn.execute("INSERT OR REPLACE INTO store VALUES (?, ?)", (key, json.dumps(value)))
        await conn.commit()

    @staticmethod
    async def get(key, default=None):
        async with conn.execute("SELECT value FROM store WHERE key=?", (key,)) as cursor: row = await cursor.fetchone()
        return json.loads(row[0]) if row else default
    
    @staticmethod
    async def append(key,value,append:bool=True):
        data = await db.get(key)
        if append:
            data.append(value)
        else:
            data += value
        await db.set(key,data)