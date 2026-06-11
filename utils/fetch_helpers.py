import discord
from bot import bot

async def get_channel(channel_id: int) -> discord.abc.GuildChannel | None:
    channel = bot.get_channel(channel_id)
    if channel:
        return channel
    return await bot.fetch_channel(channel_id)

async def get_message(channel: discord.abc.GuildChannel | int, message_id: int) -> discord.Message:
    if isinstance(channel, int):
        channel = await get_channel(channel)
    return await channel.fetch_message(channel)