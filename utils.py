import discord
import logging
from bot import bot
from config import channels, emojis
from utils import *


async def get_channel(channel_id: int) -> discord.abc.GuildChannel | discord.Thread | None:
    channel = bot.get_channel(channel_id)
    if channel:
        return channel
    return await bot.fetch_channel(channel_id)

async def get_message(channel: discord.abc.GuildChannel | int, message_id: int) -> discord.Message | None:
    if isinstance(channel, int):
        channel = await get_channel(channel)
    if channel is None:
        return
    return await channel.fetch_message(message_id)


async def is_valid(
        payload: discord.RawReactionActionEvent,
        correct_id: int | None,
        correct_channel: int | None = channels['guess'],
        correct_count: int | None = 1
) -> bool:
    """
    NOTE: Only works with custom emojis
    """
    if correct_channel is not None:
        if payload.channel_id != correct_channel:
            return False
        
    if correct_id is not None:
        if payload.emoji.id != correct_id:
            return False
        
    if correct_count is not None:
        message = await get_message(payload.channel_id, payload.message_id)
        #Get the count of the first occcurence of the correct emoji (0 in case of None)
        reaction = next((r.count for r in message.reactions if r.emoji.id == correct_id), 0)
        if  reaction != correct_count:
            return False
        
    return True