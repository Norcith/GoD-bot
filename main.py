import logging

import aiohttp
import discord

import config
from database.tables import init as init_db
from objects import bot


@bot.event
async def on_ready():
    logging.info("Bot online")


""" @bot.event
async def close():
    await bot.session.close()
    logging.warning("Bot offline") """


@bot.event
async def setup_hook():
    logging.basicConfig(level=15)
    logging.addLevelName(15, "P-DEBUG")

    await init_db()

    bot.session = aiohttp.ClientSession()  # pyright: ignore ( reportAttributeAccessIssue)

    for i in config.cogs:
        await bot.load_extension(i)

    bot.tree.clear_commands(guild=discord.Object(config.guild_id))
    await bot.tree.sync()
    # await bot.tree.sync(guild=discord.Object(config.guild_id))
    logging.info("Commands synced")


bot.run(config.bot_token)
