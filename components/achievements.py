from database.control import db
from components.data_management import achieve
import datetime

async def win(message):
    author = message.author.id
    #Dreamcrusher
    if await db.get("last_winner") != message.author.id and await db.get("win_streak") >= 1:
        await achieve("dreamcrusher",author)
    #TODO:Test streak achievements
    #Back to back
    if await db.get("last_winner") == message.author.id and await db.get("win_streak") == 1:
        await achieve("backtoback",author)
    #Let others win
    if await db.get("last_winner") == message.author.id and await db.get("win_streak") == 2:
        await achieve("backtobacktoback",author)
    #Pure genius strategy
    if await db.get("hints") == []:
        await achieve("puregeniusstrategy",author)
    #Already
    msg1 = datetime.datetime.fromisoformat(await db.get('round_start_time'))
    msg2 = message.created_at
    if msg1 and (msg1 - msg2) <= datetime.timedelta(minutes=10):
        await achieve('already',author)    

async def on_message(message):
    author = message.author.id
    #Flawless
    await db.add("adv_flawless",1,author)
    messages = await db.get('adv_flawless')
    if messages.get(str(author),None) >= 5:
        await achieve('flawless',author)
    #Already
    hints = await db.get('hints')
    if len(hints) == 1:
        await db.set('round_start_time',str(message.created_at))


async def bad_reaction(message):
    messages = await db.get("adv_flawless")
    messages.pop(str(message.author.id))
    await db.set('adv_flawless',messages)

async def brilliant_reaction(message):
    await achieve('brilliant',message.author.id)