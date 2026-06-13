import logging
import aiohttp
from config import bot_token
from bot import bot
from database.control import init as db_init

@bot.event
async def on_ready():
    logging.info("Bot online")

@bot.event
async def close():
    await bot.session.close()
    logging.warning("Bot offline")
    
@bot.event
async def setup_hook():
    logging.basicConfig(level=19)
    logging.addLevelName(19, "P-DEBUG")

    await db_init()

    bot.session = aiohttp.ClientSession()

    await bot.load_extension("cogs.achievements")
    await bot.load_extension("cogs.leaderboard")
    await bot.tree.sync()

bot.run(bot_token)