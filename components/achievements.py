from database.control import db
from components.data_management import achieve

async def pre_win(message):
    author = message.author.id
    #Dreamcrusher
    if int(await db.get("last_winner")) != message.author.id and int(await db.get("win_streak")) >= 1:
        await achieve("dreamcrusher",author)
    #Pure genius strategy
    if await db.get("hints") == []:
        await achieve("puregeniusstrategy",author)