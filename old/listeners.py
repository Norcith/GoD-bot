import nextcord
from nextcord.ext import commands
from config import channels, emojis, roles
from components import achievement_logic, host_utils,data_management
from database.control import db
from bot import bot

class listeners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.channel.id == channels["guess"]:
            if nextcord.utils.get(message.role_mentions, id=roles['ping']): #Pin message
                await host_utils.pin(message)
                await data_management.on_hint(message) #Cotains 'Already?' achievement

            else:   #Call on message achievements
                await achievement_logic.on_message(message)


    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        #Fetch channel
        channel = self.bot.get_channel(payload.channel_id)
        if not channel:
            channel = self.bot.fetch_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)

        if payload.channel_id == channels["guess"]:
            if payload.emoji.id in [emojis['inaccuracy']['id'],emojis['mistake']['id'],emojis['blunder']['id']]:    #Bad reaction achievements
                await achievement_logic.bad_reaction(message)

            if payload.emoji.id == emojis['brilliant']['id']: #Brilliant reaction achievements
                await achievement_logic.brilliant_reaction(message)

            if payload.emoji.id == emojis['great']['id']: #Great reaction achievements
                await achievement_logic.great_reaction(message)

            #Correct reaction achievements
            if payload.emoji.id == emojis["correct"]["id"]:
                reaction = nextcord.utils.get(message.reactions, emoji__name=emojis["correct"]["name"])
                if reaction and reaction.count == 1:

                        await achievement_logic.win(message) #On win achievements
                        await host_utils.unpin() #Unpin
                        await data_management.update_win(message) #Update win

@bot.slash_command(name="achievement",description="Grant or revoke an achievement")
async def achievement(interaction:nextcord.Interaction, 
                      user: nextcord.Member = nextcord.SlashOption(description="The user to grant the achievement to"), 
                      achievement: nextcord.Role = nextcord.SlashOption(description="The achievement role to grant"), 
                      revoke: bool = nextcord.SlashOption(description="Whether the achievement should be revoked instead of granted", default = False)):
    await host_utils.achievement_manager(interaction, user, achievement, revoke)

"""     @nextcord.message_command(name="Mark wrong until here")
    async def test(self, interaction: nextcord.Interaction, message: nextcord.Message):
        await host_utils.mark_as_wrong(interaction,message) """


def setup(bot):
    bot.add_cog(listeners(bot))