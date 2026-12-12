import logging
import sys

import aiohttp
import discord
from async_event_bus import EventBus
from discord.ext import commands
from loguru import logger


class AmazingBot(commands.Bot):
    session: aiohttp.ClientSession | None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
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
    BUS_HANDLERS: dict[str, list]

    async def cog_load(self):
        for event, handlers in self.BUS_HANDLERS.items():
            for h in handlers:
                bus.on(event)(h)

    async def cog_unload(self):
        for event, handlers in self.BUS_HANDLERS.items():
            for h in handlers:
                bus.unsubscribe(event, h)


class ReportableError(Exception):
    pass


class LoggableError(Exception):
    pass


class KiaiError(LoggableError):
    pass


class _Default:
    pass


_DEFAULT = _Default()

intents = discord.Intents.default()
intents.reactions = True
intents.members = True
intents.message_content = True
bot = AmazingBot(intents=intents, command_prefix="!")

logger.remove()
logger.level("ALERT", 35, "<red><bold>")
logger.add(sys.stderr, level=20)
# logger.add(test, level=30, format="{message}", enqueue=True)


class DiscordToLoguru(logging.Handler):
    """AI black magic W"""

    def emit(self, record: logging.LogRecord):
        logger.patch(
            lambda r: r.update(
                name=record.name,
                function=record.funcName,
                line=record.lineno,
            )
        ).opt(exception=record.exc_info).log(record.levelname, record.getMessage())


bus = EventBus()  # HACK: Modules using the logger are imported through discord-py's auto cog importing         #fmt: skip
