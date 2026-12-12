import os

import aiosqlite
from loguru import logger

import config

from .wrapper import DynamicTable, StaticTable

conn = None

wins = None
support = None
advancements = None


async def init():
    global conn
    global wins, support, advancements

    DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")
    conn = await aiosqlite.connect(DB_PATH)

    support = StaticTable(conn, "main", str)
    wins = StaticTable(conn, "wins", int)
    advancements = DynamicTable(
        conn, "advancements", config.table_defaults["advancements"]
    )
    await support.init()
    await wins.init()
    await advancements.init()

    logger.success("Database initialized")
