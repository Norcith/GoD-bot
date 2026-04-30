import nextcord, logging, asyncio
from nextcord.ext import commands
from config import *
from database.control import init

logging.basicConfig(level=logging.INFO)
bot = commands.Bot()
init()


@bot.message_command()
        

@bot.listen()
async def on_message(message):
    if message.channel.id == guess_channel:
        await misc.pin(message)

@bot.listen()
async def on_raw_reaction_add(payload):
    if payload.channel_id == guess_channel and payload.emoji.id == 1497346262385557536:
        message = await bot.get_channel(payload.channel_id).fetch_message(payload.message_id)
        for reaction in message.reactions:
            if str(reaction.emoji) == "<:Correct:1497346262385557536>" and reaction.count == 1:
                await misc.unpin()


bot.run(bot_token)