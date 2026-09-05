import logging

import discord
from discord import app_commands
from discord.ext import commands

import config
import utils
from objects import *


async def upd_achievement(
    member: discord.Member, achievement: discord.Role, revoke: bool
):
    # Check if role is valid
    try:
        xp = config.achievements[config.achievements_reverted[achievement.id]]["xp"]
    except KeyError:
        raise ReportableError("❌ Not an achievement role")

    if revoke:
        # Check if user is eligible
        if discord.utils.get(member.roles, id=achievement.id) is None:
            raise ReportableError("❌ The user doesn't have this achievement")

        # Update xp
        try:
            await utils.addxp(member.id, xp * -1000)
        except RuntimeError:
            raise LoggableError("xp")

        # Update role
        try:
            await member.remove_roles(achievement)
        except (discord.HTTPException, discord.Forbidden):
            raise LoggableError("role")

    else:
        # Check if user is eligible
        if discord.utils.get(member.roles, id=achievement.id) is not None:
            raise ReportableError("❌ The user already has this role")

        # Update xp
        try:
            await utils.addxp(member.id, xp * 1000)
        except RuntimeError:
            raise LoggableError("xp")

        # Update role
        try:
            await member.add_roles(achievement)
        except (discord.HTTPException, discord.Forbidden):
            raise LoggableError("role")


class Achievement_commands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logging.info("Cog 'achievement_commands' loaded.")

    @commands.has_role(config.roles["host"])
    @app_commands.command(
        name="achievement", description="Grant or revoke an achievement"
    )
    @app_commands.describe(
        member="The user to affect",
        achievement="The achievement in question",
        revoke="Whether to revoke the achievement or not",
    )
    async def achieve(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        achievement: discord.Role,
        revoke: bool = False,
    ):
        ERROR_MESSAGES = {
            "role": "The xp has been updated but the role hasn't.",
            "xp": "the operation failed. This is likely related to granting the xp.",
        }
        await interaction.response.defer(ephemeral=True)
        try:
            await upd_achievement(member, achievement, revoke)
            await interaction.followup.send(
                f"Achievement sucessfully {'removed' if revoke else 'granted'}",
                ephemeral=True,
            )
        except ReportableError as error:
            await interaction.followup.send(str(error), ephemeral=True)
        except LoggableError as error:
            message = (ERROR_MESSAGES.get(str(error), "An unknown error occured"),)
            await interaction.followup.send(f"{message}\n{config.error_message}")
        # TESME: error messages


class Achievements(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


async def setup(bot):
    await bot.add_cog(Achievement_commands(bot))
    await bot.add_cog(Achievements(bot))
