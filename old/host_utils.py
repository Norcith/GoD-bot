from config import channels, emojis, roles, achievements
from bot import bot
from database.control import db
from components.data_management import addxp, calc_xp
import nextcord,asyncio


async def pin(message):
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
 

""" async def achievement_manager(interaction, user, achievement, revoke):
    author = await interaction.guild.fetch_member(interaction.user.id)
    member = await interaction.guild.fetch_member(user.id)
    role = achievement.id

    if not nextcord.utils.get(author.roles, id=roles['host']):
        await interaction.send(content="You do not have the required permissions to do this.", ephemeral=True)
        return
    adv = None
    for i in achievements:
        item = achievements[i]
        if item['id'] == role:
            adv = item
            break
    if adv is None:
        await interaction.send(content="Not an achievement role.", ephemeral=True)
        return
    
    if revoke:
        if not nextcord.utils.get(member.roles, id=role):
            await interaction.send(content="The member doesn't have this role!", ephemeral=True)
            return
        await member.remove_roles(nextcord.Object(role))
        xp = adv['xp'] * -1
        if xp != 0: await addxp(user.id, calc_xp(xp))
    else:
        if nextcord.utils.get(member.roles, id=role):
            await interaction.send(content="The member already has this role!", ephemeral=True)
            return
        await member.add_roles(nextcord.Object(role))
        xp = adv['xp']
        if xp != 0: await addxp(user.id, calc_xp(xp))
    
    await interaction.send(content="Operation *should* have been completed succesfully", ephemeral=True) """


""" #TODO: Prevent reacing to "xx has pinned" messages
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
    ], return_exceptions=True) """
    