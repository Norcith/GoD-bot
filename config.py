from dotenv import load_dotenv
import os

load_dotenv(override=True,verbose=True)
bot_token = str(os.getenv('DISCORD_KEY'))
kiai_token = str(os.getenv('KIAI_KEY'))

guild_id = 1497267597631029329
owner_id = 1165220639460818994


ignore_cogs = 1
cogs = [
    "cogs.dev",
    "cogs.achievements",
    "cogs.leaderboard"
]

app_commands_choices = {
    'dev': {
        "Stop bot":"close",
        "Reload all extensions":"reload"
    }
}

variables = {
    'last_winner'  :0,
    'win_streak'   :0,
    'hints'        :[],
    '24h_winners'  :[],
    'adv_flawless' :{},
    'adv_great'    :[]
             }


channels = {
    'guess':1497267598663090188,
    'leaderboard':1515732338091491379,
    'commands': 1516160448091652166
    }

emojis = {
    'correct':      {'name':"Correct", 'id':1497346262385557536},
    'wrong':        {'name':"Wrong", 'id':1497346219683352586},
    'brilliant':    {'name':"Brilliant", 'id':1500174330724614215},
    'great':        {'name':"Great", 'id':1500174092689739859},
    'inaccuracy':   {'name':"Inaccuracy", 'id':1500129521377214654},
    'mistake':      {'name':"Mistake", 'id':1500129453848793199},
    'blunder':      {'name':"Blunder", 'id':1500129408722141235}
    }

roles = {
    'ping':1497268204714852544,
    'host': 1502304039763710164
    }

rarities = ['🟢','🟡','🟠','🔵']
achievements = {
    'dreamcrusher': {'label':"Dreamcrusher",'xp':10,'id':1500514541832765501,'rarity':1},
    'puregeniusstrategy': {'label':"Pure. Genius. Strategy.",'xp':40,'id':1500514591568953467,'rarity':2},
    'flawless': {'label':"Flawless",'xp':5,'id':1500514622397218977,'rarity':1},
    'already': {'label':"Already?",'xp':20,'id':1500514658484748440,'rarity':2},
    'great': {'label':"Brilliant?",'xp':10,'id':1500514679632695397,'rarity':1},
    'brilliant': {'label':"Brilliant.",'xp':0,'id':1500514702826930288,'rarity':1},
    'backtoback': {'label':"Back to back!",'xp':10,'id':1500514953902293013,'rarity':1},
    'backtobacktoback': {'label':"Let others win!",'xp':20,'id':1500514978493370480,'rarity':2},
}

#####################
# DYNAMIC VARIABLES #
#####################

achievements_reverted = dict((achievements[i]['id'], i) for i in achievements)