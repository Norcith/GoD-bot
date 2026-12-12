import aiohttp
import discord
from discord.ext import commands

from src import config
from src.database import tables as db
from src.logs import logger


class BetterCog(commands.Cog):
    def __init__(self):
        logger.success(f"Cog '{self.qualified_name}' loaded")


class AmazingBot(commands.Bot):
    session: aiohttp.ClientSession | None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session = None

    async def setup_hook(self):
        self.session = aiohttp.ClientSession()
        await db.init()
        for ext in config.extensions:
            await self.load_extension(ext)

    async def close(self):
        await super().close()
        if db.conn is not None:
            await db.conn.close()
        if self.session is not None:
            await self.session.close()

    async def add_cog(self, cog: commands.Cog, /, **kwargs):
        if cog.qualified_name in config.disabled_cogs:
            logger.info(f"Cog {cog.qualified_name} is disabled")
            return
        await super().add_cog(cog, **kwargs)


intents = discord.Intents.default()
intents.reactions = True
intents.members = True
intents.message_content = True
bot = AmazingBot(intents=intents, command_prefix="!")
