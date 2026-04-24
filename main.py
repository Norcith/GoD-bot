import os
import nextcord
from nextcord.ext import commands
import logging

logging.basicConfig(level=logging.WARNING)

guild_id = os.getenv('GUILD_ID')
bot_token = os.getenv('DISCORD_TOKEN')

bot = commands.Bot()


@bot.listen()
async def on_message(message):
    if message.channel.id == 1497267598663090188:
        await message.add_reaction("<:Wrong:1497346219683352586>")

bot.run(bot_token)