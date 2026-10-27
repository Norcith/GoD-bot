import asyncio

import discord
from discord import app_commands
from discord.ext import commands
from loguru import logger

import config
from utils import log  # noqa F401


async def setup(bot):
    await bot.add_cog(DevTools(bot))


class DevTools(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logger.success("Cog 'dev' loaded.")

    @app_commands.command(name="dev", description="Owner-only bot-related commands")
    @app_commands.describe(action="The action to run")
    @app_commands.choices(
        action=[
            app_commands.Choice(name=name, value=value)
            for name, value in config.app_commands_choices["dev"].items()
        ]
    )
    async def dev(self, interaction: discord.Interaction, action: str):
        if interaction.user.id != config.owner_id:
            await interaction.response.send_message("Who do you think you are")
            return  # TODO: doxx users trying to use it

        match action:
            case "reload":
                success = True
                logger.success("Reloading cogs")
                for i in config.cogs[config.ignore_cogs :]:
                    try:
                        await self.bot.reload_extension(i)
                    except Exception as e:
                        logger.warning(f"Failed to reload cog '{i}': {e}")
                        success = False
                await interaction.response.send_message(
                    "Reloaded cogs" if success else "Some cogs weren't reloaded",
                    ephemeral=True,
                )

            case "stop":
                await interaction.response.send_message("Shutting bot down...")
                await self.bot.close()

            case _:
                await interaction.response.send_message(
                    "Unknown command", ephemeral=True
                )
