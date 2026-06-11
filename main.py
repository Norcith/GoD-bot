import logging
import asyncio
from config import bot_token
from bot import bot
from database.control import init as db_init

@bot.event
async def on_ready():
    logging.info("Bot online")

@bot.event
async def on_close():
    logging.warning("Bot offline")

async def main():
    logging.basicConfig(level=19)
    logging.addLevelName(19, "P-DEBUG")

    await db_init()

    async with bot:
        await bot.load_extension("cogs.leaderboard")
        await bot.start(bot_token)

asyncio.run(main())