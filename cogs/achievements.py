import logging
from typing import ClassVar

import discord
from async_event_bus import EventContext
from discord import app_commands
from discord.ext import commands

import config
import database.tables as db
import utils
from objects import *  # noqa: F401, RUF100  # noqa: F401, RUF100
from utils import log  # noqa: F401, RUF100  # noqa: F401, RUF100


async def achieve(
    member: discord.Member,
    achievement: discord.Role | int | str,
    revoke: bool = False,
    announce: bool = True,
):
    role = achievement
    if isinstance(role, str):
        role = config.achievements[role]["id"]
    if isinstance(role, int):
        role = await utils.get_role(role)
        if role is None:
            raise LoggableError("role")

    adv_id = role.id
    # Check if role is valid
    try:
        data = config.achievements[config.achievements_reverted[adv_id]]
    except KeyError:
        raise ReportableError("❌ Not an achievement role")

    xp = data["xp"]
    if revoke:
        # Check if member is eligible
        if discord.utils.get(member.roles, id=adv_id) is None:
            raise ReportableError("❌ The member doesn't have this achievement")

        # Update xp
        try:
            await utils.addxp(member.id, xp * -1000)
        except RuntimeError:
            raise LoggableError("xp")

        # Update role
        try:
            await member.remove_roles(role)
        except (discord.HTTPException, discord.Forbidden):
            raise LoggableError("role")

    else:
        # Check if member is eligible
        if discord.utils.get(member.roles, id=adv_id) is not None:
            raise ReportableError("❌ The member already has this role")

        # Update xp
        try:
            await utils.addxp(member.id, xp * 1000)
        except RuntimeError:
            raise LoggableError("xp")

        # Update role
        try:
            await member.add_roles(role)
        except (discord.HTTPException, discord.Forbidden):
            raise LoggableError("role")

    # Announce achievement
    if announce and not revoke:
        channel = await utils.get_channel(config.channels["achievements"])
        assert channel is not None
        await channel.send(
            f"{member.mention} got {config.rarities[data['rarity']]} '{data['label']}' ({xp}k)"
        )


class Achievement_commands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logging.info("Cog 'achievement_commands' loaded.")

    achievement = app_commands.Group(
        name="acheviement", description="Grant or revoke an achievement"
    )

    ERROR_MESSAGES: ClassVar[dict[str, str]] = {
        "role": "The xp has been updated but the role hasn't.",
        "xp": "the operation failed. This is likely related to granting the xp.",
    }

    @app_commands.check(utils.is_allowed)
    @achievement.command(name="grant", description="Grant an achievement to a member")
    @app_commands.describe(
        member="The affected member",
        achievement="The achievement in question",
        announce="(Defaults to true) Whether to send a message pinging the members in #guess-or-die-achievers",
    )
    async def adv_grant(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        achievement: discord.Role,
        announce: bool = True,
    ):
        await interaction.response.defer(ephemeral=True)
        try:
            await achieve(member, achievement, False, announce)
            await interaction.followup.send(
                "Achievement sucessfully granted.",
                ephemeral=True,
            )
        except ReportableError as error:
            await interaction.followup.send(str(error), ephemeral=True)
        except LoggableError as error:
            message = (self.ERROR_MESSAGES.get(str(error), "An unknown error occured"),)
            await interaction.followup.send(f"{message}\n{config.error_message}")

    @app_commands.check(utils.is_allowed)
    @achievement.command(
        name="revoke", description="Revoke an achievement from a member"
    )
    @app_commands.describe(
        member="The affected member",
        achievement="The achievement in question",
    )
    async def adv_revoke(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        achievement: discord.Role,
    ):
        await interaction.response.defer(ephemeral=True)
        try:
            await achieve(member, achievement, True, False)
            await interaction.followup.send(
                "Achievement sucessfully revoked.",
                ephemeral=True,
            )
        except ReportableError as error:
            await interaction.followup.send(str(error), ephemeral=True)
        except LoggableError as error:
            message = (self.ERROR_MESSAGES.get(str(error), "An unknown error occured"),)
            await interaction.followup.send(f"{message}\n{config.error_message}")


class Achievements(BusCog):
    def __init__(self, bot):
        self.bot = bot
        self.BUS_HANDLERS = {"win": [(self.winstreaks, 2), self.pure_genius]}
        logging.info("Cog 'achievements' loaded.")

    @staticmethod
    async def grant(winner: discord.Member, achievement: str):
        try:
            await achieve(winner, achievement)
        except ReportableError:
            return
        except LoggableError:
            ...  # TODO: Handle error

    async def winstreaks(self, ctx: EventContext):
        winner = ctx.args[0]
        winner_id = winner.id
        streak = await db.support.get("adv.win_streak", 0)
        last_winner = await db.support.get("adv.last_winner")
        new_streak = streak + 1

        if winner_id == last_winner:
            # Checks are lowered by 1 since winstreak hasn't been incremented yet
            if streak == 1:
                await self.grant(winner, "backtoback")
            if streak == 2:
                await self.grant(winner, "letotherswin")
        else:
            new_streak = 1
            if streak >= 2:
                await self.grant(winner, "dreamcrusher")

        await db.support.set("adv.win_streak", new_streak)
        await db.support.set("adv.last_winner", winner_id)

    async def pure_genius(
        self, ctx: EventContext
    ):  # WARNING: Relies on pinned_messages list
        if not (await db.support.get("pinned_messages", [])):
            await self.grant(ctx.args[0], "puregeniusstrategy")


async def setup(bot):
    await bot.add_cog(Achievement_commands(bot))
    await bot.add_cog(Achievements(bot))
