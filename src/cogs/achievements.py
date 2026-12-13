import discord
from src.bus import BusCog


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

        self.BUS_HANDLERS = {}
