import aiohttp, logging, nextcord, datetime
from config import guild_id,kiai_token,achievements,channels,rarities
from bot import bot
from database.control import db


async def addxp(user:int, xp:int):
    async with aiohttp.ClientSession() as session:
        async with session.patch(
            f"https://www.kiai.app/api/v2/{guild_id}/member/{user}/xp",
            headers={
                "authorization": kiai_token,
                "Content-Type": "application/json"
            },
            json={"xp": xp}
        ) as response:
            data = await response.json()
            if response.status != 200:
               logging.error(f"xp operation failed for {user}: {data}")

def calc_xp(xp): 
    return xp * 1000

async def achieve(achievement:str, user:int, isCollector:bool=False):
    achievement = achievements[achievement]
    guild = await bot.fetch_guild(guild_id)
    member = await guild.fetch_member(user)
    id = achievement['id']
    role = await guild.fetch_role(id)
    xp = achievement['xp']
    rarity = achievement['rarity']
    channel = await bot.fetch_channel(channels['announce'])

    if not nextcord.utils.get(member.roles, id=id):
        await channel.send(f"<@{user}> got \'{achievement['label']}\' {rarities[rarity]} " + (f"({xp}k)" if xp != 0 else ""))       
        await addxp(user, calc_xp(xp))
        
        #'Collector' achievements
        if not isCollector:
            COLLECTOR_TARGET = 10
            roles = {role for role in member.roles}
            valid = {adv['id'] for adv in achievements.values() if adv['rarity'] == rarity}
            owned = list(roles & valid)
            if (len(owned) + 1) == COLLECTOR_TARGET: achieve(achievement=f"collector{rarity}", user=user, isCollector=True)

        await member.add_roles(role) #Collector has to be granted before granting actual achievement to avoid any delay issues

async def update_win(message):
    id = message.author.id
    if await db.get("last_winner") == id:
        await db.add("win_streak", 1)
    else:
       await db.set("win_streak", 0)
       await db.set("last_winner", id)

    await db.set("adv_flawless",{})
    await db.set("round_start_time",None)
    await db.set("hints",[])

async def on_hint(message):
    #Achievement - Already
    hints = await db.get('hints')
    if len(hints) == 1:
        await db.set('round_start_time', message.created_at.replace(tzinfo=None).isoformat())