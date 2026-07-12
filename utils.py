import discord
import logging
from bot import bot
import config

#################
# GET FUNCTIONS #
#################

async def get_channel(channel_id) -> discord.abc.GuildChannel | discord.Thread | None:
    channel = bot.get_channel(channel_id)
    if channel:
        return channel
    return await bot.fetch_channel(channel_id)

async def get_message(channel, message_id) -> discord.Message | None:
    if isinstance(channel, int):
        channel = await get_channel(channel)
    if channel is None:
        return
    return await channel.fetch_message(message_id)

async def get_guild() -> discord.Guild | None:
    guild = bot.get_guild(config.guild_id)
    if guild:
        return guild
    return await bot.fetch_guild(config.guild_id)

async def get_user(user_id) -> discord.User | None:
    user = bot.get_user(user_id)
    if user:
        return user
    return await bot.fetch_user(user)

async def get_member(user_id) -> discord.Member | None:
    guild = await get_guild()
    member = guild.get_member(user_id)
    if member:
        return member
    return await guild.fetch_member(user_id)

async def get_role(role_id) -> discord.Role | None:
    guild = await get_guild()
    member = guild.get_role(role_id)
    if member:
        return member
    return await guild.fetch_role(role_id)

###################

async def is_valid(
        payload: discord.RawReactionActionEvent,
        correct_id: int | None,
        correct_channel: int | None = config.channels['guess'],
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

async def addxp(user:int, xp:int):
    async with bot.session.patch(
        f"https://www.kiai.app/api/v2/{config.guild_id}/member/{user}/xp",
        headers={
            "authorization": config.kiai_token,
            "Content-Type": "application/json"
        },
        json={"xp": xp}
    ) as response:
        data = await response.json()
        if response.status != 200:
           raise RuntimeError(data)

def log(msg):
    logging.log(19, msg)
