import json


class Table:
    def __init__(self, conn, name, defaults=None):
        self.name = name
        self.conn = conn
        self.defaults = defaults or {}

    async def init(self):
        await self.conn.execute(
            f"CREATE TABLE IF NOT EXISTS {self.name} (key TEXT PRIMARY KEY, value TEXT)"
        )
        await self.conn.commit()

        for variable, default in self.defaults.items():
            if await self.get(variable) == None:
                await self.set(variable, default)

    async def set(self, key, value):
        await self.conn.execute(
            f"INSERT OR REPLACE INTO {self.name} VALUES (?, ?)",
            (key, json.dumps(value)),
        )
        await self.conn.commit()

    async def get(self, key, default=None):
        async with self.conn.execute(
            f"SELECT value FROM {self.name} WHERE key=?", (key,)
        ) as cursor:
            row = await cursor.fetchone()
        return json.loads(row[0]) if row else default

    async def dump(self):
        async with self.conn.execute(f"SELECT key, value FROM {self.name}") as cursor:
            rows = await cursor.fetchall()
            return {k: json.loads(v) for k, v in rows}
