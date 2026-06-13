import logging
import aiohttp
from config import *
from bot import bot
from database.control import init as init_db
from database.tables import wins as db_wins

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

    await init_db()
    await db_wins.init()

    bot.session = aiohttp.ClientSession()

    for i in  cogs:
        await bot.load_extension(i)
    """ bot.tree.clear_commands(guild=discord.Object(guild_id))
    await bot.tree.sync() """
    await bot.tree.sync(guild=discord.Object(guild_id))

bot.run(bot_token)