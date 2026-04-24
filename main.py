import os
import nextcord
from nextcord.ext import commands
import logging

logging.basicConfig(level=logging.WARNING)

guild_id = 1497267597631029329
bot_token = os.getenv('DISCORD_TOKEN')
guess_channel = 1497267598663090188
host_channel = 1497267978259927151

bot = commands.Bot()


@bot.slash_command(description="Set the item for the next round", guild_ids=[guild_id])
async def set_item(ctx, item:str):
    if ctx.channel.id == host_channel:
        await ctx.send("Test")

@bot.listen()
async def on_message(message):
    if message.channel.id == guess_channel:
        await message.add_reaction("<:Wrong:1497346219683352586>")

bot.run(bot_token)