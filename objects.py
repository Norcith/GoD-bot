import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.reactions = True
intents.members = True
intents.message_content = True

bot = commands.Bot(intents=intents, command_prefix="!")


class ReportableError(Exception):
    pass


class LoggableError(Exception):
    pass
