import discord
from async_event_bus import MultipleError
from discord.ext import commands

from src import config, event_processing, utils
from src.bot import BetterCog
from src.bus import evbus
from src.errors import Abort
from src.logs import logger


async def setup(bot):
    await bot.add_cog(Events(bot))


class Events(BetterCog):
    def __init__(self, bot):
        self.bot = bot
        super().__init__()

    ##
    @staticmethod
    async def send_event(key, *args, expand=False, **kwargs):
        prepare = getattr(event_processing, key, None)
        if prepare is not None:
            kwargs = {}
            try:
                args = await prepare(*args, **kwargs)
            except Abort:
                return
        try:
            await evbus.emit(
                key, *args, **kwargs, expand_args=expand, expand_kwargs=expand
            )
        except MultipleError as e:
            for exc in e.exceptions:
                logger.opt(exception=exc).error(f"'{key}' event failed!")

    ##
    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):

        # Win
        if await utils.is_valid(payload, [config.emojis["correct"]["id"]]):
            await self.send_event("win", payload)

        # Guess
        if await utils.is_valid(
            payload, [config.emojis["correct"]["id"], config.emojis["wrong"]["id"]]
        ):
            member = payload.member
            message = await utils.get_message(payload.channel_id, payload.message_id)
            await self.send_event("guess", member, message)

        # Negative reaction
        if await utils.is_valid(
            payload,
            [config.emojis["blunder"]["id"], config.emojis["mistake"]["id"]],
            config.emojis["inaccuracy"]["id"],
        ):
            member = payload.member
            await self.send_event("negative_react", member)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):

        # Hint
        if (
            config.roles["ping"] in message.raw_role_mentions
            and not message.content.startswith(config.hint_escape)
            and await utils.is_allowed(message.author)
        ):
            await self.send_event("hint", message)
