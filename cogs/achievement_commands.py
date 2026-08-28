import logging

import discord
from discord import app_commands
from discord.ext import commands

import config
import utils


async def setup(bot):
    await bot.add_cog(Achieve(bot))

class Achieve(commands.Cog):


class Achieve(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logging.info("Cog 'achievements' loaded.")

    @app_commands.command(
        name="achievement", description="Grant or revoke an achievement"
    )
    @app_commands.describe(
        member="The user to affect",
        achievement="The achievement in question",
        revoke="Whether to revoke the achievement or not",
    )
    async def achievement(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        achievement: discord.Role,
        revoke: bool = False,
    ):
        await interaction.response.defer(ephemeral=True)

        async def handle_error(type):
            error_header = "❌ An error occured."
            if type == "role":
                error_header = "⚠️ The XP has been updated but the role hasn't."
            logging.error(
                f"{type} update failed (manual achieve) | user={member.id} role={achievement.id} xp={xp} revoke={revoke}",
                exc_info=True,  # noqa LOG014
            )
            await interaction.followup.send(
                error_header + config.error_message, ephemeral=True
            )

        # Check - Permission
        if discord.utils.get(interaction.user.roles, id=config.roles["host"]) is None:  # pyright: ignore[reportAttributeAccessIssue]
            await interaction.followup.send("❌ Missing permissions", ephemeral=True)
            return
        # Check - Valid role
        try:
            xp = config.achievements[config.achievements_reverted[achievement.id]]["xp"]
        except KeyError:
            await interaction.followup.send(
                "❌ Not a valid achievement role", ephemeral=True
            )
            return

        if revoke:
            if discord.utils.get(member.roles, id=achievement.id) is None:
                await interaction.followup.send(
                    "❌ The user doesn't have this role", ephemeral=True
                )
                return
            try:
                await utils.addxp(member.id, xp * -1000)
            except RuntimeError:
                await handle_error("xp")
                return
            try:
                await member.remove_roles(achievement)
            except (discord.HTTPException, discord.Forbidden):
                await handle_error("role")
                return
        else:
            if discord.utils.get(member.roles, id=achievement.id) is not None:
                await interaction.followup.send(
                    "❌ The user already has this role", ephemeral=True
                )
                return
            try:
                await utils.addxp(member.id, xp * 1000)
            except RuntimeError:
                await handle_error("xp")
                return
            try:
                await member.add_roles(achievement)
            except (discord.HTTPException, discord.Forbidden):
                await handle_error("role")
                return
        await interaction.followup.send("Operation completed successfully")
