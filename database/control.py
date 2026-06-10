import aiosqlite,json,os
from config import variables

DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")

async def init():
    global conn
    conn = await aiosqlite.connect(DB_PATH)
    await conn.execute("CREATE TABLE IF NOT EXISTS store (key TEXT PRIMARY KEY, value TEXT)")
    await conn.commit()

    for variable, default in variables.items():
        if await db.get(variable) == None:
            await db.set(variable,default)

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
    async def add(key,value,additional=None):
        additional = str(additional)
        types = {int:0,str:""}
        data = await db.get(key)
        if isinstance(data, list):
            data.append(value)
        elif isinstance(data, dict):
            data[additional] = data.get(additional,types[type(value)]) + value
        else:
            data += value
        await db.set(key,data)