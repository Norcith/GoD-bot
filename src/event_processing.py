"""
Pre-processing of arguments and general data before it gets emitted.
All functions should match the event key and return a tuple.
"""

import discord

from src import utils
from src.database import tables as db
from src.errors import Abort


async def win(interaction: discord.RawReactionActionEvent):
    # Prevent double react
    message_id = interaction.message_id
    if message_id == await db.support.get("last_win_msg"):
        raise Abort
    await db.support.set("last_win_msg", message_id)

    # Update round state
    premove_end = await db.support.get("premove_end", 0)
    await db.support.set("premove_end", None)

    user_id = interaction.message_author_id
    if user_id is None:
        raise Abort

    member = interaction.member
    message = await utils.get_message(interaction.channel_id, interaction.message_id)

    # Calculate streak
    last_winner = await db.support.get("last_winner", -1)
    win_streak = await db.support.get("win_streak", 0)
    await db.support.set("old_win_streak", win_streak)
    if user_id == last_winner:
        win_streak += 1
    else:
        await db.support.set("last_winner", user_id)
        win_streak = 1
    await db.support.set("win_streak", win_streak)

    return (member, message, premove_end)


async def hint(message: discord.Message):
    if await db.support.get("premove_end", None) is None:
        timestamp = utils.message_timespamp(message)
        await db.support.set("premove_end", timestamp)

    return (message,)
