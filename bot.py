import os
import discord
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

guild_id = int(os.environ["EMOJI_SERVER_ID"])
token = os.environ["DISCORD_TOKEN"]

class MyClient(discord.Client):    
    def __init__(self, *, intents: discord.Intents, **options):
        super().__init__(intents=intents)
        self.tree = discord.app_commands.CommandTree(self)

    async def setup_hook(self):
        guild = discord.Object(id=guild_id)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
    


intents = discord.Intents.default()
intents.message_content = True
client = MyClient(intents=intents)

@client.event
async def on_ready():
    
    print(f'Logged in as {client.user} (ID: {client.user.id})') # type: ignore
    print('------')


@client.tree.command()
async def hello(interaction: discord.Interaction):
    """Says hello!"""
    await interaction.response.send_message(f'hello, {interaction.user.mention}')


endmin_embed = discord.Embed(
    title="Endmin",
    description="A picture of endmin",
    color=discord.Color.yellow(),
)
endmin_embed.set_image(url="attachment://endmin.png")

@client.tree.command()
async def endmin(interaction: discord.Interaction):
    """Shows a picture of endmin"""
    image_path = Path(__file__).resolve().parent / "assets/operator/F_Endministrator_Splash.png"

    with image_path.open("rb") as image:
        picture = discord.File(image, filename="endmin.png")
        await interaction.response.send_message(embed=endmin_embed, file=picture)

client.run(token)
