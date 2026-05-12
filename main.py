import nextcord, logging
from logging import warning
from nextcord.ext import commands
from config import bot_token,channels
from bot import bot

logging.basicConfig(level=19)
logging.addLevelName(19, "P-DEBUG")

@bot.event
async def on_ready():
    logging.info("Bot online")
    from database.control import init
    await init()

@bot.event
async def on_close():
    logging.warning("Bot offline")

bot.load_extension("listeners")
bot.run(bot_token)