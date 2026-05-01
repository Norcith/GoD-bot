from nextcord.ext import commands
import nextcord

intents = nextcord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(intents=intents)