from src.bus import BusCog


async def setup(bot):
    await bot.add_cog(AutoAchievements(bot))


class AutoAchievements(BusCog):
    def __init__(self, bot):
        self.bot = bot
        super().__init__()

        self.BUS_HANDLERS = {}
