import discord
import logging
from discord.ext import commands
from discord import app_commands
from bot import bot
from utils import *
from config import achievements_reverted, achievements, roles

def log(msg):
    logging.log(19,msg)

async def setup(bot):
    await bot.add_cog(Achieve(bot))

class Achieve(commands.Cog):

    def __init__(self, bot: commands.bot):
        self.bot = bot

    @app_commands.command(
        name="achievement",
        description="Grant or revoke an achievement"
    )
    @app_commands.describe(
        member="The user to affect",
        achievement="The achievement in question",
        revoke="Whether to revoke the achievement or not"
    )
    async def achieve(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        achievement: discord.Role,
        revoke: bool = False
    ):
        await interaction.response.defer(ephemeral=True)

        ERROR_MESSAGE = """
            This may be caused by:
            - Missing permissions
            - The requested user or role no longer exists
            - Rate limitting (try again in a few minutes)
            - A discord internal error
        """
        async def handle_error(type):
            error_header = "❌ An error occured."
            if type == 'role':
                error_header = "⚠️ The XP has been updated but the role hasn't."
            logging.error(
                f"{type} update failed (manual achieve) | user={member.id} role={achievement.id} xp={xp} revoke={revoke}",
                exc_info=True
            )
            await interaction.followup.send(error_header + ERROR_MESSAGE, ephemeral=True)

        #Check - Permission
        if discord.utils.get(interaction.user.roles, id=roles['host']) is None:
            await interaction.followup.send("❌ Missing permissions", ephemeral=True)
            return
        #Check - Valid role
        try:
            xp = achievements[achievements_reverted[achievement.id]]['xp']
        except KeyError:
            await interaction.followup.send(f"❌ Not a valid achievement role", ephemeral=True)
            return

        if revoke:
            if discord.utils.get(member.roles, id=achievement.id) is None:
                await interaction.followup.send(f"❌ The user doesn't have this role", ephemeral=True)
                return
            try:
                await addxp(member.id, xp*-1000)
            except RuntimeError:
                await handle_error('xp')
                return
            try:
                await member.remove_roles(achievement)
            except discord.HTTPException:
                await handle_error('role')
                return
        else:
            if discord.utils.get(member.roles, id=achievement.id) is not None:
                await interaction.followup.send(f"❌ The user already has this role", ephemeral=True)
                return
            try:
                await addxp(member.id, xp*1000)
            except RuntimeError:
                await handle_error('xp')
                return
            try:
                await member.add_roles(achievement)
            except discord.HTTPException:
                await handle_error('role')
                return
        interaction.followup.send("Operation completed successfully")