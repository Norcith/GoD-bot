import functools

import aiohttp
import discord

from src import config
from src.bot import bot
from src.errors import KiaiError


class _Default:
    pass


_DEFAULT = _Default()


async def is_valid(
    payload: discord.RawReactionActionEvent,
    correct_ids: list[int] | None,
    correct_channel: int | None | _Default = _DEFAULT,
    correct_count: int | None = 1,
) -> bool:
    """Validate a custom emoji event and check the count of any allowed emoji."""

    if isinstance(correct_channel, _Default):
        correct_channel = config.channels["guess"]

    if correct_channel is not None and payload.channel_id != correct_channel:
        return False

    emoji_id = payload.emoji.id
    if correct_ids is not None and emoji_id not in correct_ids:
        return False

    if correct_count is not None:
        counted_ids = correct_ids if correct_ids is not None else [emoji_id]
        message = await get_message(payload.channel_id, payload.message_id)
        return isinstance(message, discord.Message) and any(
            r.count == correct_count and getattr(r.emoji, "id", None) in counted_ids
            for r in message.reactions
        )

    return True


async def addxp(user: int, xp: int):
    try:
        async with bot.session.patch(  # pyright: ignore[reportOptionalMemberAccess]
            f"https://www.kiai.app/api/v2/{config.guild_id}/member/{user}/xp",
            headers={
                "authorization": config.kiai_token,
                "Content-Type": "application/json",
            },
            json={"xp": xp},
        ) as response:
            if response.status != 200:
                raise KiaiError(f"{response.status}: {await response.text()}")
    except (aiohttp.ClientError, TimeoutError) as e:
        raise KiaiError(str(e)) from e


def message_timespamp(message: discord.Message):
    return int(message.created_at.timestamp() * 1000)


#################
# Get functions #
#################


async def get_channel(
    channel_id: int,
) -> discord.abc.GuildChannel | discord.Thread | discord.abc.PrivateChannel | None:
    channel = bot.get_channel(channel_id)
    if channel is not None:
        return channel

    try:
        return await bot.fetch_channel(channel_id)
    except discord.HTTPException:
        return None


async def get_message(
    channel: int | discord.abc.Messageable,
    message_id: int,
) -> discord.Message | None:
    fetched_channel = channel
    if isinstance(channel, int):
        fetched_channel = await get_channel(channel)

    if not isinstance(fetched_channel, discord.abc.Messageable):
        return None

    try:
        return await fetched_channel.fetch_message(message_id)
    except discord.HTTPException:
        return None


async def get_guild() -> discord.Guild | None:
    guild = bot.get_guild(config.guild_id)
    if guild is not None:
        return guild

    try:
        return await bot.fetch_guild(config.guild_id)
    except discord.HTTPException:
        return None


async def get_user(user_id: int) -> discord.User | None:
    user = bot.get_user(user_id)
    if user is not None:
        return user

    try:
        return await bot.fetch_user(user_id)
    except discord.HTTPException:
        return None


async def get_member(user_id: int) -> discord.Member | None:
    guild = await get_guild()
    if guild is None:
        return None

    member = guild.get_member(user_id)
    if member is not None:
        return member

    try:
        return await guild.fetch_member(user_id)
    except discord.HTTPException:
        return None


async def get_role(role_id: int) -> discord.Role | None:
    guild = await get_guild()
    if guild is None:
        return None

    role = guild.get_role(role_id)
    if role is not None:
        return role

    try:
        return await guild.fetch_role(role_id)
    except discord.HTTPException:
        return None


##############
# Decorators #
##############


async def is_allowed(member: discord.Member | discord.User) -> bool:
    return isinstance(member, discord.Member) and (
        member.guild_permissions.administrator
        or any(r.id == config.roles["host"] for r in member.roles)
    )


async def p_is_allowed(interaction: discord.Interaction) -> bool:
    """Should be used with @app_commands.check()"""
    member = interaction.user
    return await is_allowed(member)


def needs_member(func):
    @functools.wraps(func)
    async def wrapper(self, ctx):
        if ctx.args[0] is None:
            return
        await func(self, ctx)

    return wrapper
