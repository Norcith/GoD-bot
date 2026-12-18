import json
from typing import Any, TypeVar, overload

import aiosqlite

T = TypeVar("T")


class StaticTable:
    def __init__(self, conn: aiosqlite.Connection, name: str, key_type):
        self.conn = conn
        self.name = name
        self.key_type = key_type

    async def init(self):
        await self.conn.execute(
            f"CREATE TABLE IF NOT EXISTS {self.name} (key TEXT PRIMARY KEY, value TEXT)",
        )
        await self.conn.commit()

    async def set(self, key: str | int, value: Any):
        value = json.dumps(value)
        await self.conn.execute(
            f"INSERT INTO {self.name} (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (str(key), value),
        )
        await self.conn.commit()

    @overload
    async def get(self, key: str | int) -> Any | None: ...
    @overload
    async def get(self, key: str | int, default: T) -> T: ...

    async def get(self, key: str | int, default: T | None = None) -> T | None:
        cursor = await self.conn.execute(
            f"SELECT value FROM {self.name} WHERE key = ?", (str(key),)
        )
        data = await cursor.fetchone()
        if data is None or data[0] is None:
            return default
        else:
            return json.loads(data[0])

    async def dump(self) -> dict:
        cursor = await self.conn.execute(f"SELECT * FROM {self.name}")
        data = await cursor.fetchall()
        return {self.key_type(i[0]): json.loads(i[1]) for i in data}


class DynamicTable:
    def __init__(self, conn: aiosqlite.Connection, name: str, columns: list):
        self.conn = conn
        self.name = name
        self.columns = columns

    async def init(self):
        extra = ", ".join(i + " TEXT" for i in self.columns)
        sql = f"CREATE TABLE IF NOT EXISTS {self.name} (user TEXT PRIMARY KEY{', ' + extra if extra else ''})"
        await self.conn.execute(sql)
        await self.conn.commit()
        cursor = await self.conn.execute(f"PRAGMA table_info({self.name})")
        existing = [row[1] for row in await cursor.fetchall()]
        for column in self.columns:
            if column not in existing:
                await self.conn.execute(
                    f"ALTER TABLE {self.name} ADD COLUMN {column} TEXT"
                )

        await self.conn.commit()

    async def set(self, user: int, column: str, value: Any):
        if column not in self.columns:
            raise ValueError(f"Unknown column: {column}")

        value = json.dumps(value)
        await self.conn.execute(
            f"INSERT INTO {self.name} (user, {column}) VALUES (?, ?) ON CONFLICT(user) DO UPDATE SET {column} = excluded.{column}",
            (str(user), value),
        )
        await self.conn.commit()

    @overload
    async def get(self, user: int, column: str) -> Any | None: ...
    @overload
    async def get(self, user: int, column: str, default: T) -> T: ...

    async def get(self, user: int, column: str, default: T | None = None) -> T | None:
        if column not in self.columns:
            raise ValueError(f"Unknown column: {column}")

        cursor = await self.conn.execute(
            f"SELECT {column} FROM {self.name} WHERE user = ?", (str(user),)
        )
        data = await cursor.fetchone()
        if data is None or data[0] id None:
            return default
        
        return json.loads(data[0])

    async def set_column(self, column: str, value: Any):
        if column not in self.columns:
            raise ValueError(f"Unknown column: {column}")

        await self.conn.execute(
            f"UPDATE {self.name} SET {column} = ?",
            (json.dumps(value),),
        )
        await self.conn.commit()
