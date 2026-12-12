import discord
from async_event_bus import MultipleError
from discord.ext import commands

from src import config, utils
from src.bot import BetterCog
from src.bus import evbus
from src.logs import logger


async def setup(bot):
    await bot.add_cog(Events(bot))


class Events(BetterCog):
    def __init__(self, bot):
        self.bot = bot
        super().__init__()

    @staticmethod
    async def send_event(key, *args, expand=True, **kwargs):
        try:
            await evbus.emit(
                key, *args, **kwargs, expand_args=expand, expand_kwargs=expand
            )
        except MultipleError as e:
            for exc in e.exceptions:
                logger.opt(exception=exc).error(f"'{key}' event failed!")

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        if await utils.is_valid(payload, config.emojis["correct"]["id"]):
            await self.send_event("win")
