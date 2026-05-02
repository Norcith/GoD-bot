import aiohttp, logging, nextcord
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
               logging.warning(f"addxp failed for {user}: {data}")

async def achieve(achievement:str, user:int):
    achievement = achievements[achievement]
    guild = await bot.fetch_guild(guild_id)
    member = await guild.fetch_member(user)

    id = achievement['id']
    role = await guild.fetch_role(id)
    xp = achievement["xp"]
    if not nextcord.utils.get(member.roles, id=id):

        channel = await bot.fetch_channel(channels["guess"])
        await channel.send(
            f"<@{user}> got \'{achievement["label"]}\' {rarities[achievement["rarity"]]}" + (f"({xp}k)" if xp != 0 else "")
            )
        await addxp(user, xp*1000)
        await member.add_roles(role)

async def update_win(message):
    id = message.author.id
    logging.log(level=19,msg=id)
    if int(await db.get("last_winner")) == id:
        await db.append("win_streak", 1, append=False)
        logging.log(level=19,msg=True)
    else:
       await db.set("win_streak", 0)
       await db.set("last_winner", id)
       logging.log(level=19,msg=False)