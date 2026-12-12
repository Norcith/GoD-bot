import discord
from discord import app_commands
from loguru import logger

from src import config
from src.bot import bot
from src.errors import ReportableError
from src.logs import DiscordToLoguru


@bot.event
async def on_ready():
    logger.success("Bot online")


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
        logger.log("ALERT", f"Unhandled error: {error!s}")
        message = "❌ An unknown error occured\n" + config.error_message

    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)


if __name__ == "__main__":
    bot.run(config.bot_token, log_handler=DiscordToLoguru())
