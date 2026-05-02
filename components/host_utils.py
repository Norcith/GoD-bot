from config import channels, emojis
from bot import bot
from database.control import db
import nextcord,asyncio


async def pin(message):
    if nextcord.utils.get(message.role_mentions, id=1497268204714852544): #TODO: replace id wih config var
        if not message.pinned:
            await message.pin()
            await db.add("hints", message.id)

async def unpin():
    hints = await db.get("hints")
    channel = bot.get_channel(channels["guess"])
    async def fetch_and_unpin(hint):
        try:
            msg = await channel.fetch_message(int(hint))
            await msg.unpin()
        except nextcord.NotFound:
            pass
    await asyncio.gather(*[fetch_and_unpin(h) for h in hints])
    await db.set("hints",[])


#TODO: Prevent reacing to "xx has pinned" messages
async def mark_as_wrong(interaction: nextcord.Interaction, message: nextcord.Message):
    await interaction.response.defer(ephemeral=True)
    before = message
    found = False
    to_react = [message] # Immediately append interaction message as it will be ignored by the history.
    channel = message.channel
    while True:
        batch = [msg async for msg in channel.history(limit=25,before=before)]
        if not batch: break
        before = batch[-1]
        for msg in batch:
            if msg.reactions:
                for reaction in msg.reactions:
                    if getattr(reaction.emoji, "id", None) == emojis["wrong"]["id"] or getattr(reaction.emoji, "id", None) == emojis["correct"]["id"]:
                        found = True
                        break
            to_react.append(msg)
            if found: break
        if found:break
    await interaction.followup.send(f"Reacting to {len(to_react)} messages. This may take a bit...")
    to_react.pop()

    wrong = emojis['wrong']
    await asyncio.gather(*[
        msg.add_reaction(f"<:{wrong['name']}:{wrong['id']}>")
        for msg in to_react
    ], return_exceptions=True)
    