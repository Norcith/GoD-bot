import os

import aiosqlite

import config

from .wrapper import Table

conn = None

wins = None
support = None


async def init():
    global conn
    global wins, support

    DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")
    conn = await aiosqlite.connect(DB_PATH)

    support = Table(conn, "main")
    wins = Table(conn, "wins")
    advancements = Table(conn, "advancements", config.table_defaults["advancements"])
    await support.init()
    await wins.init()
    await advancements.init()
