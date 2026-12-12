import aiosqlite
from loguru import logger

from src import config
from src.database.wrapper import DynamicTable, StaticTable

conn = None

wins = None
support = None
achievements = None


async def init():
    global conn
    global wins, support, achievements

    conn = await aiosqlite.connect(config.DB_PATH)

    support = StaticTable(conn, "main", str)
    wins = StaticTable(conn, "wins", int)
    achievements = DynamicTable(
        conn, "achievements", config.table_defaults["achievements"]
    )
    await support.init()
    await wins.init()
    await achievements.init()

    logger.success("Database initialized")
