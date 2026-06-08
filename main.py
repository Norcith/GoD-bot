import nextcord, logging, asyncio
from nextcord.ext import commands
from config import bot_token
from bot import bot
from database.tables import db, wins
from database.control import init as db_init

logging.basicConfig(level=19)
logging.addLevelName(19, "P-DEBUG")


async def startup():
    await db_init()

    await db.init()
    await wins.init()

@bot.event
async def on_ready():
    logging.info("Bot online")

@bot.event
async def on_close():
    logging.warning("Bot offline")

asyncio.run(startup())
bot.load_extension("listeners")
bot.run(bot_token)