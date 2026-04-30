import aiohttp
from config import guild_id

async def addxp(user:int, xp: int):
    async with aiohttp.ClientSession() as session:
        async with session.patch(
            f"https://www.kiai.app/api/v2/{guild_id}/member/{user}/xp",
            headers={
                "authorization": "aGl0aGVyZTE0OTcyNzAwMDczOTczNTU2NDI=.Ux39SqnWScZAQxMIiMPpuboBLHNpuF",
                "Content-Type": "application/json"
            },
            json={"xp": xp}
        ) as response:
            data = await response.json()