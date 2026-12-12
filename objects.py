import sys

import aiohttp
import discord
from async_event_bus import EventBus, ExceptionStrategy
from discord.ext import commands
from loguru import logger

__all__ = ["BusCog", "LoggableError", "ReportableError", "bot", "bus"]


class AmazingBot(commands.Bot):
    session: aiohttp.ClientSession | None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)  # whatever that does
        self.session = None
        self.startup_hooks = []
        self.shutdown_hooks = []

    async def setup_hook(self):
        self.session = aiohttp.ClientSession()
        for hook in self.startup_hooks:
            await hook()

    async def close(self):
        await super().close()
        for hook in self.shutdown_hooks:
            await hook()
        if self.session is not None:
            await self.session.close()


class BusCog(commands.Cog):
    BUS_HANDLERS: dict[str, list] = {}

    async def cog_load(self):
        for event, handlers in self.BUS_HANDLERS.items():
            for h in handlers:
                weight = 1
                if isinstance(h, tuple):
                    weight = h[1]
                    h = h[0]

                bus.on(event, weight=weight)(h)

    async def cog_unload(self):
        for event, handlers in self.BUS_HANDLERS.items():
            for h in handlers:
                if isinstance(h, tuple):
                    h = h[0]
                bus.unsubscribe(event, h)


class ReportableError(Exception):
    pass


class LoggableError(Exception):
    pass


class KiaiError(LoggableError):
    pass


intents = discord.Intents.default()
intents.reactions = True
intents.members = True
intents.message_content = True
bot = AmazingBot(intents=intents, command_prefix="!")

logger.remove()
logger.level("ALERT", 35, "<red><bold>")
logger.add(sys.stderr, level=20)
# logger.add(test, level=30, format="{message}", enqueue=True)

bus = EventBus(exception_strategy=ExceptionStrategy.RAISE)  # HACK: Modules using the logger are imported through discord-py's auto cog importing         #fmt: skip
