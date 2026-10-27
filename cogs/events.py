import discord
from discord.ext import commands
from loguru import logger

import config
import database.tables as db
import utils
from objects import bus


class Event_listeners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logger.success("Cog 'events' loaded.")

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        message_id = payload.message_id
        if (
            any(r.id == config.roles["host"] for r in payload.member.roles)
            and await utils.is_valid(payload, config.emojis["correct"]["id"])
            and await db.support.get("last_win_msg", 0) != message_id
        ):
            user_id = payload.message_author_id
            assert user_id is not None
            await bus.emit("win", await utils.get_member(user_id), message_id)


async def setup(bot):
    await bot.add_cog(Event_listeners(bot))
