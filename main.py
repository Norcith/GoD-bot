import logging

import aiohttp
import discord
from discord import app_commands

import config
from database.tables import init as init_db
from objects import ReportableError, bot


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


@bot.tree.error
async def on_app_command_error(
    interaction: discord.Interaction, e: app_commands.AppCommandError
):
    error = e
    if isinstance(e, app_commands.CommandInvokeError):
        error = e.original  # get the actual error

    if isinstance(error, app_commands.CheckFailure):
        message = "❌ You can't use this command"

    elif isinstance(error, ReportableError):
        message = str(error)

    else:
        logging.error(f"Unhandled error: {str(error)}")
        message = "❌ An unknown error occured\n" + config.error_message

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


bot.run(config.bot_token)
