import database.control
from bot import bot
from components.data_management import achieve

async def on_win(message):
    #Dreamcrusher
    if int(await database.get("last_winner")) == message.user.id and int(await database.get("win_streak")) >= 1:
        achieve("dreamcrusher",message.user.id)