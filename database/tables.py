import os
import aiosqlite
from .wrapper import Table
from config import *

conn = None

wins = None
test = None

async def init():
    global conn
    global wins, test

    DB_PATH = os.path.join(os.path.dirname(__file__), "bot.db")
    conn = await aiosqlite.connect(DB_PATH)

    wins = Table(conn, "wins")
    test = Table(conn, "test")
    await wins.init()
    await test.init()