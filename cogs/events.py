import logging

import discord
from discord.ext import commands

import config
import utils
from objects import bus


class Event_listeners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        logging.info("Cog 'events' loaded.")

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        if any(
            r.id == config.roles["host"] for r in payload.member.roles
        ) and await utils.is_valid(payload, config.emojis["correct"]["id"]):
            user_id = payload.message_author_id
            assert user_id is not None
            await bus.emit("win", await utils.get_member(user_id))


async def setup(bot):
    await bot.add_cog(Event_listeners(bot))
