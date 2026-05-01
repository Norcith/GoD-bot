import aiohttp
from config import guild_id,kiai_token

async def addxp(user:int, xp: int):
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