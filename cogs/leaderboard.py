import discord
import logging
import config
import utils
from utils import log
from discord.ext import commands
from discord import app_commands
import database.tables as db

def get_win_treshold(win_count: int, thresholds: list[int]) -> int:
    """
    NOTE: Tresholds must be sorted
    """
    result = 0
    for i, treshold in enumerate(thresholds):
        if win_count >=treshold:
            result = i
    return result


def get_ids(ids: dict, thresholds: list[int]) -> list:
    thresholds = sorted(thresholds)
    grouped = [[] for _ in thresholds]

    for user, wins in ids.items():
        idx = get_win_treshold(wins, thresholds)
        grouped[idx].append(user)

    return grouped

async def update_leaderboard():
    channel = await utils.get_channel(config.channels['leaderboard'])
    try:
        message_id = await db.support.get("leaderboard.leaderboard_id", default=0)
        message = await  utils.get_message(channel, message_id)
    except (discord.NotFound or discord.HTTPException):
        view=LeaderBoardView(True)
        message = await channel.send(view=view)
        await db.support.set("leaderboard.leaderboard_id", message.id)

    win_data = await db.wins.dump()
    view = LeaderBoardView(False, win_data)
    await message.edit(view=view)



class LeaderBoardView(discord.ui.LayoutView):

    def __init__(self, loading, ids=None):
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
                            discord.ui.TextDisplay("# Guess or Die Leaderboard\nUpdates automatically after every round"),
                            accessory=discord.ui.Thumbnail("https://cdn.discordapp.com/emojis/1358053886799249611.webp"),
                        )
                    )

    @staticmethod
    def _part(role_id: int, treshold: int, users: list | None):
        header = f"## <@&{role_id}> - {treshold} {'win' if treshold == 1 else 'wins'}"
        names = ""
        if users:
             names = "\n" + ' '.join(f"<@{ping}>" for ping in users)
        return discord.ui.TextDisplay(header + names)

    def build_body(self) -> discord.ui.Container:
        thresholds = sorted(config.winroles.keys())

        groups = get_ids(self.ids, thresholds)

        body = []

        for current, users in zip(thresholds, groups):
            role_id = config.winroles[current]

            body.append(discord.ui.Separator(spacing=discord.SeparatorSpacing.large))
            body.append(self._part(role_id, current, users))

        body.reverse()
        body.append(discord.ui.TextDisplay("-# Add credits here or something"))

        return discord.ui.Container(*body)



async def setup(bot):
    await bot.add_cog(Leaderboard(bot))

class Leaderboard(commands.Cog):

    def __init__(self, bot: commands.bot):
        self.bot = bot
        logging.info("Cog 'leaderboard' loaded.")


    @app_commands.command(
        name = "update_leaderboard",
        description="Referesh or resend the leaderboard in the configured channel"
    )
    async def reload_leaderboard(
        self,
        interaction: discord.Interaction
    ):
        await interaction.response.defer(ephemeral=True)
        if discord.utils.get(interaction.user.roles, id=config.roles['host']) is None:
            await interaction.followup.send("❌ Missing permissions", ephemeral=True)
            return

        try:
            await update_leaderboard()
            await interaction.followup.send("Operation completed successfully", ephemeral=True)
        except Exception as e:
            logging.error("Manual leaderboard update failed: " + str(e))
            await interaction.followup.send("❌ An error occurred", ephemeral=True)



    @staticmethod
    async def _perform_updates(interaction: discord.Interaction, member: discord.Member, amount: int):
        add = amount >= 0

        if discord.utils.get(interaction.user.roles, id=config.roles['host']) is None:
            await interaction.followup.send("❌ Missing permissions", ephemeral=True)
            return

        wins = await db.wins.get(member.id, default=0)
        wins += amount

        thresholds = sorted(config.winroles.keys()) #All win roles counts
        idx = get_win_treshold(wins, thresholds) #Max role the user has
        current_roles = {role.id for role in member.roles} #Current roles
        desired_roles = set(config.winroles.values()) #All role ids

        wanted_roles = desired_roles & current_roles #Filtered roles

        tresholds_add = thresholds[:idx + 1] #Roles above the user's target
        tresholds_remove = thresholds[idx + 1:] #Roles under the user's target

        ids_add = set(config.winroles.get(t) for t in tresholds_add) #Ids of roles to add
        ids_remove = set(config.winroles.get(t) for t in tresholds_remove) #Ids of roles to remove

        intersect_add = list(ids_add - wanted_roles)
        intersect_remove = list(ids_remove & wanted_roles)

        error = []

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

        except (discord.HTTPException, discord.Forbidden):
            error.append("- The win roles haven't been updated\n")

        try:
            if add:
                await  utils.addxp(member.id, config.win_xp)
            else:
                await  utils.addxp(member.id, -config.win_xp)
        except (discord.HTTPException, discord.Forbidden):
            error.append("- The xp hasn't been updated\n")

        await db.wins.set(member.id, wins)

        if error:
            await interaction.followup.send(
                "⚠️ The following error(s) occured:\n"
                + "".join(error)
                + "The rest has been updated successfully. The leaderboard will still show the correct win count on its next update.\n"
                + config.error_message,
                ephemeral=True
            )
        else:
            await interaction.followup.send(
                "Operation completed successfully",
                ephemeral=True
            )


    win = app_commands.Group(
            name= "wins",
            description= "View or edit a user's wins"
        )

    @win.command(
        name= "get",
        description= "Query a user's win count. No permissions required"
    )
    @app_commands.describe(
        user= "The user to query the wins from"
    )
    async def win_query(
        self,
        interaction: discord.Interaction,
        user: discord.User | None = None
    ):
        if user is None:
            target = interaction.user
        else:
            target = user
        ephemeral = not interaction.channel or interaction.channel.id != config.channels['commands']
        log(interaction.channel.id)
        log(config.channels['commands'])
        log(interaction.channel_id)
        log(ephemeral)
        count = await db.wins.get(target.id, default=0)
        await interaction.response.send_message(f"{target.display_name} has **{count}** registered {'win' if count == 1 else 'wins'}", ephemeral=ephemeral)

    @win.command(
        name= "change",
        description= "Add or remove wins from a user"
    )
    @app_commands.describe(
        member= "The user to add/remove the wins from",
        amount= "The amount of wins to add. Defaults to 1. Can be negative"
    )
    async def win_change(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, -100, 100] = 1
    ):
        await interaction.response.defer(ephemeral=True)
        await self._perform_updates(interaction, member, amount)

    @win.command(
        name= "set",
        description= "Set a user's wins to a number."
    )
    @app_commands.describe(
        member= "The user to set wins for",
        amount= "The amount to set"
    )
    async def win_set(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        amount: app_commands.Range[int, 0, 1000]
    ):
        await interaction.response.defer(ephemeral=True)
        current_amount = await db.wins.get(member.id, default=0)
        calculated_amount = amount - current_amount
        await self._perform_updates(interaction, member, calculated_amount)
