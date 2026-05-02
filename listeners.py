import nextcord
from nextcord.ext import commands
from config import channels, emojis, roles
from components import host_utils,achievements,data_management
from database.control import db
class listeners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.channel.id == channels["guess"]:
            if nextcord.utils.get(message.role_mentions, id=roles['ping']):
                await host_utils.pin(message)
            else:
                await achievements.on_message(message)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):                
        channel = self.bot.get_channel(payload.channel_id)
        if not channel:
            channel = self.bot.fetch_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)

        if payload.channel_id == channels["guess"]:
            if payload.emoji.id in [emojis['inaccuracy']['id'],emojis['mistake']['id'],emojis['blunder']['id']]:
                #TODO: Move to achievements file
                messages = await db.get("adv_flawless")
                messages.pop(str(message.author.id))
                await db.set('adv_flawless',messages)

            if payload.emoji.id == emojis["correct"]["id"]:

                reaction = nextcord.utils.get(message.reactions, emoji__name=emojis["correct"]["name"])
                if reaction and reaction.count == 1:

                        await achievements.pre_win(message)
                        await host_utils.unpin()
                        await data_management.update_win(message)
                        await achievements.post_win(message)

    @nextcord.message_command(name="Mark wrong until here")
    async def test(self, interaction: nextcord.Interaction, message: nextcord.Message):
        await host_utils.mark_as_wrong(interaction,message)

def setup(bot):
    bot.add_cog(listeners(bot))