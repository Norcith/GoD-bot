import aiohttp, logging
from config import guild_id,kiai_token,achievements,channels,rarities
from bot import bot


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
    #TODO: Check if user already has achievement
    xp = achievement["xp"]
    channel = await bot.fetch_channel(channels["guess"])
    await channel.send(
        f"<@{user.id}> got \'{achievement["label"]}\' {rarities[achievement["rarity"]]}" + (f"({xp}k)" if xp != 0 else "")
        )
    await addxp(user, xp*1000)