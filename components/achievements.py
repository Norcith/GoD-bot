from database.control import db
from components.data_management import achieve

async def pre_win(message):
    author = message.author.id
    #Dreamcrusher
    if await db.get("last_winner") != message.author.id and await db.get("win_streak") >= 1:
        await achieve("dreamcrusher",author)
    #Pure genius strategy
    if await db.get("hints") == []:
        await achieve("puregeniusstrategy",author)

async def post_win(message):
    pass


async def on_message(message):
    await db.add("adv_flawless",1,message.author.id)


async def bad_reaction(message):
    messages = await db.get("adv_flawless")
    messages.pop(str(message.author.id))
    await db.set('adv_flawless',messages)

async def brilliant_reaction(message):
    achieve('brilliant')