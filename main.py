import discord
from discord import app_commands
from loguru import logger

import config
import database.tables as db
from objects import ReportableError, bot


@bot.event
async def on_ready():
    logger.success("Bot online")


async def init_db():
    await db.init()


async def load_cogs():
    for ext in config.cogs:
        await bot.load_extension(ext)
    bot.tree.clear_commands(guild=discord.Object(config.guild_id))
    await bot.tree.sync()


async def stop_db():
    if db.conn is not None:
        await db.conn.close()


bot.startup_hooks += [init_db, load_cogs]  # DB before cogs, since cogs use it
bot.shutdown_hooks.append(stop_db)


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
        logger.log("ALERT", f"Unhandled error: {str(error)}")
        message = "❌ An unknown error occured\n" + config.error_message

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


if __name__ == "__main__":
    bot.run(config.bot_token)
