from database.control import db
from components.data_management import achieve
import datetime 

async def win(message):
    author = message.author.id
    #Dreamcrusher
    if await db.get("last_winner") != message.author.id and await db.get("win_streak") >= 1:
        await achieve("dreamcrusher",author)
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
    round_start = await db.get('round_start_time')
    if round_start:
        msg1 = datetime.datetime.fromisoformat(str(round_start)).replace(tzinfo=None)
        msg2 = message.created_at.replace(tzinfo=None)
        if (msg2 - msg1) <= datetime.timedelta(minutes=10):
            await achieve('already',message.author.id)

async def on_message(message):
    author = message.author.id
    #Flawless
    if await db.get("hints") != []:
        await db.add("adv_flawless",1,author)
        messages = await db.get('adv_flawless')
        if messages.get(str(author),None) >= 8:
            await achieve('flawless',author)
    #Great
    greats = await db.get('adv_great')
    if author in greats:
        greats.pop(author)
        await db.set('adv_great', greats)
        """FIXME:   File "/Users/auguste/Desktop/Repositories/You'll never knoooww/components/achievements.py", line 38, in on_message
    greats.pop(author)
    ~~~~~~~~~~^^^^^^^^
IndexError: pop index out of range"""

    

async def bad_reaction(message):
    messages = await db.get("adv_flawless")
    messages.pop(str(message.author.id))
    await db.set('adv_flawless',messages)

async def great_reaction(message):
    author = message.author.id
    if author in await db.get('adv_great'): 
        await achieve('great', author)
    else:
        await db.add('adv_great', author)

async def brilliant_reaction(message):
    await achieve('brilliant',message.author.id)