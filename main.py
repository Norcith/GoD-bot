import logging
import asyncio
import aiohttp
from config import bot_token
from bot import bot
from database.control import init as db_init

@bot.event
async def on_ready():
    logging.info("Opening Kiai session")
    bot.session = aiohttp.ClientSession()
    await bot.tree.sync()
    logging.info("Bot online")

@bot.event
async def close():
    logging.info("Closing Kiai session")
    await bot.session.close()
    logging.warning("Bot offline")

async def main():
    logging.basicConfig(level=19)
    logging.addLevelName(19, "P-DEBUG")

    await db_init()

    async with bot:
        await bot.load_extension("cogs.achievements")
        await bot.start(bot_token)

asyncio.run(main())