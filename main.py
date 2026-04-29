import os
import nextcord
from nextcord.ext import commands
import logging
import asyncio
import aiohttp
import sqlite3
import json

logging.basicConfig(level=logging.INFO)

bot_token = os.getenv('DISCORD_TOKEN')
bot = commands.Bot()

conn = sqlite3.connect("bot.db")
conn.execute("CREATE TABLE IF NOT EXISTS store (key TEXT PRIMARY KEY, value TEXT)")

guild_id = 1497267597631029329
guess_channel = 1497267598663090188
host_channel = 1497267978259927151
wrong_emoji = 1497346219683352586

class database:
    @staticmethod
    def set(key, value):
        conn.execute("INSERT OR REPLACE INTO store VALUES (?, ?)", (key, json.dumps(value)))
        conn.commit()
    @staticmethod
    def get(key, default=None):
        row = conn.execute("SELECT value FROM store WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else default

    @staticmethod
    def append(key,value):
        data = database.get(key) or []
        data.append(value)
        database.set(key,data)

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

class misc:
    @staticmethod
    async def pin(message):
        if 1497268204714852544 in [ping.id for ping in message.role_mentions]:
            if not message.pinned:
                await message.pin()
                database.append("hints", message.id)

    async def unpin():
        hints = database.get("hints")
        channel = bot.get_channel(guess_channel)
        for hint in hints:
            msg = await channel.fetch_message(int(hint))
            await msg.unpin()
            database.set("hints",[])

class achievements:
    @staticmethod
    def foo():
        print("Hi")

#Mark all as wrong command
@bot.message_command()
async def test(interaction: nextcord.Interaction, message: nextcord.Message):
    await interaction.response.defer(ephemeral=True)
    before = message
    found = False
    to_react = [message] # Immediately append interaction message as it will be ignored by the history.
    channel = message.channel
    while True:
        batch = [msg async for msg in channel.history(limit=25,before=before)]
        if not batch: break
        before = batch[-1]
        for msg in batch:
            if msg.reactions:
                for reaction in msg.reactions:
                    if getattr(reaction.emoji, "id", None) == wrong_emoji:
                        found = True
                        break
            to_react.append(msg)
            if found: break
        if found:break
    await interaction.followup.send(f"Found {len(to_react)} messages to react to. This may take a bit...")
    to_react.pop()
    await asyncio.gather(*[
        msg.add_reaction("<:Wrong:1497346219683352586>")
        for msg in to_react
    ])
        

@bot.listen()
async def on_message(message):
    if message.channel.id == guess_channel:
        await misc.pin(message)

@bot.listen()
async def on_raw_reaction_add(payload):
    if payload.channel_id == guess_channel and payload.emoji.id == 1497346262385557536:
        message = await bot.get_channel(payload.channel_id).fetch_message(payload.message_id)
        for reaction in message.reactions:
            if str(reaction.emoji) == "<:Correct:1497346262385557536>" and reaction.count == 1:
                await misc.unpin()


bot.run(bot_token)