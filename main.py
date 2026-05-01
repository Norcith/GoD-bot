import nextcord, logging, asyncio
from nextcord.ext import commands
from config import bot_token,channels
from bot import bot

logging.basicConfig(level=11)

@bot.event
async def on_ready():
    from database.control import init
    await init()
    logging.log(level=logging.INFO,msg="Bot is online")

bot.load_extension("listeners")
bot.run(bot_token)