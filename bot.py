import os
import discord
from dotenv import load_dotenv

from commands.endmin import endmin
from commands.profile import profile
from commands.wiki import wiki

load_dotenv()

emoji_guild_id = int(os.environ["EMOJI_SERVER_ID"])
level_guild_id = int(os.environ["LEVEL_SERVER_ID"])
token = os.environ["DISCORD_TOKEN"]

class MyClient(discord.Client):    
    def __init__(self, *, intents: discord.Intents, **options):
        super().__init__(intents=intents)
        self.tree = discord.app_commands.CommandTree(self)

    async def setup_hook(self):
        
        emoji_guild = discord.Object(id=emoji_guild_id)
        self.tree.copy_global_to(guild=emoji_guild)
        level_guild = discord.Object(id=level_guild_id)
        self.tree.copy_global_to(guild=level_guild)
        await self.tree.sync(guild=level_guild)
        
    


intents = discord.Intents.default()
intents.message_content = True
client = MyClient(intents=intents)

# commands
client.tree.add_command(endmin)
client.tree.add_command(profile)
client.tree.add_command(wiki)

# turn on the bot yippee
@client.event
async def on_ready():
    
    print(f'Logged in as {client.user} (ID: {client.user.id})') # type: ignore
    print('------')


client.run(token)
