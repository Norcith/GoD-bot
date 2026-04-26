import os
import nextcord
from nextcord.ext import commands
import logging
import asyncio

logging.basicConfig(level=logging.INFO)

bot_token = os.getenv('DISCORD_TOKEN')
bot = commands.Bot()



class Hosting(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.guild_id = 1497267597631029329
        self.guess_channel = 1497267598663090188
        self.host_channel = 1497267978259927151
        self.wrong_emoji = 1497346219683352586


    #Pin hints
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.channel.id == self.guess_channel and 1497268204714852544 in [ping.id for ping in message.role_mentions]:
            if not message.pinned:
                await message.pin()
                open("data/hints.txt", "a").write(str(message.id) + "\n")


    #Detect when message is reacted with checkmark
    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.channel_id == self.guess_channel and payload.emoji.id == 1497346262385557536:
            message = await self.bot.get_channel(payload.channel_id).fetch_message(payload.message_id)
            for reaction in message.reactions:
                if str(reaction.emoji) == "<:Correct:1497346262385557536>" and reaction.count == 1:
                    hints = open("data/hints.txt", "r").read().split()
                    channel = self.bot.get_channel(self.guess_channel)
                    for hint in hints:
                        msg = await channel.fetch_message(int(hint))
                        await msg.unpin()
            open("data/hints.txt", "w").write("")


    #Mark all as wrong command
    @bot.message_command()
    async def test(self, interaction: nextcord.Interaction, message: nextcord.Message):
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
                        if getattr(reaction.emoji, "id", None) == self.wrong_emoji:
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



bot.add_cog(Hosting(bot))
bot.run(bot_token)