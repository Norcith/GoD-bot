import nextcord
from nextcord.ext import commands
from config import channels, emojis
from components import host_utils,achievements,data_management

class listeners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.channel.id == channels["guess"]:
            await host_utils.pin(message)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.channel_id == channels["guess"] and payload.emoji.id == emojis["correct"]["id"]:
            channel = self.bot.get_channel(payload.channel_id)
            if not channel:
                channel = self.bot.fetch_channel(payload.channel_id)
            message = await channel.fetch_message(payload.message_id)
            for reaction in message.reactions:
                correct = emojis['correct']
                if str(reaction.emoji) == f"<:{correct['name']}:{correct['id']}>" and reaction.count == 1:
                    
                    await host_utils.unpin()

    @nextcord.message_command(name="Mark wrong until here")
    async def test(self, interaction: nextcord.Interaction, message: nextcord.Message):
        await host_utils.mark_as_wrong(interaction,message)

def setup(bot):
    bot.add_cog(listeners(bot))