from config import channels, wrong_emoji
from main import bot
from database.control import db
import nextcord,asyncio

async def pin(message):
    if 1497268204714852544 in [ping.id for ping in message.role_mentions]:
        if not message.pinned:
            await message.pin()
            db.append("hints", message.id)

async def unpin():
    hints = db.get("hints")
    channel = bot.get_channel(channels['guess'])
    for hint in hints:
        msg = await channel.fetch_message(int(hint))
        await msg.unpin()
        db.set("hints",[])

async def test(interaction: nextcord.Interaction, message: nextcord.Message):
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
                    if getattr(reaction.emoji, "id", None) == wrong_emoji:
                        found = True
                        break
            to_react.append(msg)
            if found: break
        if found:break
    await interaction.followup.send(f"Found {len(to_react)} messages to react to. This may take a bit...")
    to_react.pop()
    await asyncio.gather(*[
        msg.add_reaction("<:Wrong:1497346219683352586>")
        for msg in to_react
    ])
