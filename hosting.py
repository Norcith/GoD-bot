import os
import nextcord
from nextcord.ext import commands
import logging
import asyncio

logging.basicConfig(level=logging.INFO)

class Hosting(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.guild_id = 1497267597631029329
        self.guess_channel = 1497267598663090188
        self.host_channel = 1497267978259927151

    #Pin hints
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.channel.id == self.guess_channel and 1497268204714852544 in [ping.id for ping in message.role_mentions]:
            if not message.pinned:
                await asyncio.sleep(0.1)
                await message.pin()
                with open("data/hints.txt", "a") as f:
                    f.write(str(message.id) + "\n")

    #Detect when message is reacted with checkmark
    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.channel_id == self.guess_channel and payload.emoji.id == 1497346262385557536:
            message = await self.bot.get_channel(payload.channel_id).fetch_message(payload.message_id)
            for reaction in message.reactions:
                if str(reaction.emoji) == "<:Correct:1497346262385557536>" and reaction.count == 1:
                    with open("data/hints.txt", "r") as f:
                        hints = f.read().split()
                    channel = self.bot.get_channel(self.guess_channel)
                    for hint in hints:
                        msg = await channel.fetch_message(int(hint))
                        await msg.unpin()
                    with open("data/hints.txt", "w") as f:
                        f.write("")

def setup(bot):
    bot.add_cog(Hosting(bot))

bot_token = os.getenv('DISCORD_TOKEN')
bot = commands.Bot()
bot.run(bot_token)