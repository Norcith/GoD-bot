import discord
from async_event_bus import EventBus, ExceptionStrategy
from discord.ext import commands

intents = discord.Intents.default()
intents.reactions = True
intents.members = True
intents.message_content = True

bot = commands.Bot(intents=intents, command_prefix="!")

bus = EventBus(exception_strategy=ExceptionStrategy.RAISE)  # HACK: Modules using the logger are imported through discord-py's auto cog importing         #fmt: skip


class ReportableError(Exception):
    pass


class LoggableError(Exception):
    pass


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
