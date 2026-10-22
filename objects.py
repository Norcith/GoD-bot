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
