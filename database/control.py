import aiosqlite,json,os

DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")

conn = None
async def init():
    global conn
    conn = await aiosqlite.connect(DB_PATH)


class Table:

    def __init__(self, name, defaults=None):
        self.name = name
        self.defaults = defaults or {}

    async def init(self):
        await conn.execute(f"CREATE TABLE IF NOT EXISTS {self.name} (key TEXT PRIMARY KEY, value TEXT)")
        await conn.commit()

        for variable, default in self.defaults.items():
            if await self.get(variable) == None:
                await self.set(variable,default)


    async def set(self,key, value):
        await conn.execute(f"INSERT OR REPLACE INTO {self.name} VALUES (?, ?)", (key, json.dumps(value)))
        await conn.commit()

    async def get(self,key, default=None):
        async with conn.execute(f"SELECT value FROM {self.name} WHERE key=?", (key,)) as cursor: row = await cursor.fetchone()
        return json.loads(row[0]) if row else default
    
    async def add(self,key,value,additional=None):
        additional = str(additional)
        types = {int:0,str:""}
        data = await self.get(key)
        if isinstance(data, list):
            data.append(value)
        elif isinstance(data, dict):
            data[additional] = data.get(additional,types[type(value)]) + value
        else:
            data += value
        await self.set(key,data)