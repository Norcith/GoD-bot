import discord

from src import utils
from src.bus import BusCog
from src.database import tables as db


async def setup(bot):
    await bot.add_cog(AutoAchievements(bot))


async def achieve(
    achievement_id: int,
    member: discord.Member,
    announce: bool = True,
):
    """Add a red smol dot when error"""


class AutoAchievements(BusCog):
    def __init__(self, bot):
        self.bot = bot
        super().__init__()

        self.BUS_HANDLERS = {
            "win": [
                self.backtoback,
                self.letotherswin,
                self.dreamcrusher,
                self.puregeniusstrategy,
            ],
            "guess": [
                self.flawless,
            ],
            "negative_react": [
                self.flawless_reset,
            ],
        }

    async def backtoback(self, ctx):
        member = ctx.args[0]
        if await db.support.get("win_streak", 0) == 2:
            await achieve(1500514541832765501, member)

    async def letotherswin(self, ctx):
        member = ctx.args[0]
        if await db.support.get("win_streak", 0) == 3:
            await achieve(1500514591568953467, member)

    async def dreamcrusher(self, ctx):
        member = ctx.args[0]
        old_win_streak = await db.support.get("old_win_streak", 0)
        win_streak = await db.support.get("win_streak", 0)
        if old_win_streak >= 2 and win_streak == 1:
            await achieve(1500514622397218977, member)

    async def puregeniusstrategy(self, ctx):
        member = ctx.args[0]
        message = ctx.args[1]
        premove_end = ctx.args[2]
        this_timestamp = utils.message_timespamp(message)

        if premove_end is None or this_timestamp < premove_end:
            await achieve(1500514658484748440, member)

    async def flawless(self, ctx):
        member = ctx.args[0]
        streak = await db.achievements.get(member.id, "flawless", 0)
        streak += 1
        if streak == 8:
            await achieve(-1, member)

    async def flawless_reset(self, ctx):
        member = ctx.args[0]
        await db.achievements.set(member.id, "flawless", 0)
