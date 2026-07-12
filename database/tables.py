import os
import aiosqlite
from .wrapper import Table

conn = None

wins = None
support = None

async def init():
    global conn
    global wins, support

    DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")
    conn = await aiosqlite.connect(DB_PATH)

    wins = Table(conn, "wins")
    support = Table(conn, "main")
    await wins.init()
    await support.init()
