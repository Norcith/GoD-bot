# Win-related commands (shared helpers)
# Leaderboard generation, win commands and hint pin/unpin
# TEST: Everything
from bisect import bisect_right

import async_event_bus
import discord
from discord import app_commands
from discord.ext import commands
from loguru import logger

import config
import database.tables as db
import utils
from objects import *  # noqa: F401, RUF100
from utils import log  # noqa: F401, RUF100


def get_win_treshold(win_count: int, thresholds: list[int]) -> int:
    """
    NOTE: Tresholds must be sorted
    """
    return bisect_right(thresholds, win_count) - 1  # -1 means below the first threshold


async def perform_updates(member: discord.Member, amount: int):

    wins = await db.wins.get(member.id, default=0)
    new_wins = wins + amount
    if new_wins < 0:
        raise ReportableError(
            f"This user's win count can only be decreased by up to {wins}"
        )
    await db.wins.set(member.id, new_wins)

    thresholds = sorted(config.winroles.keys())  # All win roles counts
    idx = get_win_treshold(new_wins, thresholds)  # Max role the user has
    current_roles = {role.id for role in member.roles}  # Current roles
    desired_roles = set(config.winroles.values())  # All role ids

    wanted_roles = desired_roles & current_roles  # Filtered roles

    tresholds_add = thresholds[: idx + 1]  # Roles above the user's target
    tresholds_remove = thresholds[idx + 1 :]  # Roles under the user's target

    ids_add = {config.winroles.get(t) for t in tresholds_add}  # Ids of roles to add
    ids_remove = {
        config.winroles.get(t) for t in tresholds_remove
    }  # Ids of roles to remove

    intersect_add = list(ids_add - wanted_roles)
    intersect_remove = list(ids_remove & wanted_roles)

    try:
        objs_add = []
        objs_remove = []
        for t in intersect_add:
            if t is not None:
                objs_add.append(discord.Object(t))
        for t in intersect_remove:
            if t is not None:
                objs_remove.append(discord.Object(t))

        await member.add_roles(*objs_add)
        await member.remove_roles(*objs_remove)

    except discord.HTTPException:
        raise LoggableError(
            "Neither the xp nor the roles have been updated due to an issue with the latter. The win count has been internally updated."
        )

    try:
        await utils.addxp(member.id, config.win_xp * amount)
    except RuntimeError:
        raise LoggableError(
            "The roles have been updated, but the xp hasn't. The win count has been internally updated."
        )


class LeaderBoardView(discord.ui.LayoutView):
    def __init__(self, loading: bool, ids: dict | None = None):
        super().__init__()

        self.ids = ids
        if loading:
            self.add_item(self.build_loading())
        else:
            self.add_item(self.build_header())
            self.add_item(self.build_body())

    def build_loading(self) -> discord.ui.TextDisplay:
        return discord.ui.TextDisplay("> Loading leaderboard...")

    def build_header(self) -> discord.ui.Container:
        return discord.ui.Container(
            discord.ui.Section(
                discord.ui.TextDisplay(
                    "# Guess or Die Leaderboard\nUpdates automatically after every round"
                ),
                accessory=discord.ui.Thumbnail(
                    "https://cdn.discordapp.com/emojis/1358053886799249611.webp"
                ),
            )
        )

    @staticmethod
    def _part(role_id: int, treshold: int, users: list | None):
        header = f"## <@&{role_id}> - {treshold} {'win' if treshold == 1 else 'wins'}"
        names = ""
        if users:
            names = "\n" + " ".join(f"<@{ping}>" for ping in users)
        return discord.ui.TextDisplay(header + names)

    def build_body(self) -> discord.ui.Container:
        thresholds = sorted(config.winroles.keys())
        groups = [[] for _ in thresholds]
        assert isinstance(self.ids, dict)
        for user, wins in self.ids.items():
            if wins <= 0:
                continue
            idx = get_win_treshold(wins, thresholds)
            if idx < 0:
                continue
            groups[idx].append(user)

        body = []

        for current, users in zip(thresholds, groups):
            role_id = config.winroles[current]

            body.append(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
            body.append(self._part(role_id, current, users))

        body.reverse()
        body.append(discord.ui.TextDisplay("-# Add credits here or something"))

        return discord.ui.Container(*body)


class Leaderboard(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logger.success("Cog 'leaderboard' loaded.")

    @app_commands.check(utils.is_allowed)
    @app_commands.command(
        name="update_leaderboard",
        description="Referesh or resend the leaderboard in the configured channel",
    )
    async def reload_leaderboard(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            channel = await utils.get_channel(config.channels["leaderboard"])
            assert isinstance(channel, discord.TextChannel)

            message_id = await db.support.get("leaderboard_id", default=0)
            message = await utils.get_message(channel, message_id)
            if message is None:
                view = LeaderBoardView(loading=True)
                message = await channel.send(view=view)
                await db.support.set("leaderboard_id", message.id)

            win_data = await db.wins.dump()
            view = LeaderBoardView(loading=False, ids=win_data)
            assert isinstance(message, discord.Message)
            await message.edit(view=view)

            await interaction.followup.send(
                "Operation completed successfully", ephemeral=True
            )
        except Exception:
            logger.exception("Manual leaderboard update failed")
            await interaction.followup.send("❌ An error occurred", ephemeral=True)


class Win_commands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logger.success("Cog 'win_commands' loaded.")

    win = app_commands.Group(name="wins", description="View or edit a user's wins")

    @staticmethod
    async def run_and_handle(
        interaction: discord.Interaction, member: discord.Member, amount: int
    ):
        await interaction.response.defer(ephemeral=True)
        try:
            await perform_updates(member, amount)
            await interaction.followup.send("Operation completed successfully.")

        except LoggableError as error:
            await interaction.followup.send(
                "There was an error while updating the user's wins:"
                + f"```{error}```"
                + config.error_message
            )

    @app_commands.check(utils.is_allowed)
    @win.command(name="get", description="Query a user's win count")
    @app_commands.describe(user="The user to query the wins from")
    async def win_query(
        self, interaction: discord.Interaction, user: discord.User | None = None
    ):
        if user is None:
            target = interaction.user
        else:
            target = user

        count = await db.wins.get(target.id, default=0)
        await interaction.response.send_message(
            f"{target.display_name} has **{count}** registered {'win' if count == 1 else 'wins'}",
        )

    @app_commands.check(utils.is_allowed)
    @win.command(name="change", description="Add or remove wins from a user")
    @app_commands.describe(
        member="The user to add/remove the wins from",
        amount="The amount of wins to add. Defaults to 1. Can be negative",
    )
    async def win_change(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, -100, 100] = 1,
    ):

        await self.run_and_handle(interaction, member, amount)

    @app_commands.check(utils.is_allowed)
    @win.command(name="set", description="Set a user's wins to a number.")
    @app_commands.describe(
        member="The user to set wins for", amount="The amount to set"
    )
    async def win_set(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 0, 1000],
    ):
        current_amount = await db.wins.get(member.id, default=0)
        calculated_amount = amount - current_amount
        await self.run_and_handle(interaction, member, calculated_amount)


class Hint_pinning(BusCog):
    def __init__(self, bot):
        self.bot = bot
        self.BUS_HANDLERS = {"win": [self.update_winner, (self.unpin_hints, 0)]}
        logger.success("Cog 'hint_pinning' loaded.")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):

        if message.channel.id == config.channels["guess"] and any(
            role.id == config.roles["ping"] for role in message.role_mentions
        ):
            await message.pin()
            pins = await db.support.get("pinned_messages", default=[])
            pins.append(message.id)
            await db.support.set("pinned_messages", pins)

    @utils.needs_member
    async def update_winner(self, member: async_event_bus.EventContext):
        args = member.args
        await db.support.set("last_win_msg", args[1])
        member = args[0]
        assert isinstance(member, discord.Member)
        try:
            await perform_updates(member, 1)
        except ReportableError:
            pass
        except LoggableError as error:
            ...  # TODO: Handle error

    @staticmethod
    async def unpin_hints(ctx: async_event_bus.EventContext):
        channel = await utils.get_channel(config.channels["guess"])
        assert isinstance(channel, discord.abc.Messageable)
        messages = await db.support.get("pinned_messages", default=[])
        for i in messages:
            msg = await utils.get_message(channel, i)
            if msg:
                await msg.unpin()  # MAYBE: Handle rate limits
        await db.support.set("pinned_messages", [])


async def setup(bot):
    await bot.add_cog(Leaderboard(bot))
    await bot.add_cog(Win_commands(bot))
    await bot.add_cog(Hint_pinning(bot))
