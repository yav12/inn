import os
import discord
from dotenv import load_dotenv
from pathlib import Path
import asyncio
import sys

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
        

@client.tree.command()
async def profile(interaction: discord.Interaction):
    """Fetches the Endfield profile card."""
    await interaction.response.defer(thinking=True)

    project_dir = Path(__file__).resolve().parent
    pfp_script = project_dir / "pfp.py"

    result = await asyncio.to_thread(
        lambda: __import__("subprocess").run(
            [sys.executable, str(pfp_script)],
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=60,
        )
    )

    if result.returncode != 0:
        await interaction.followup.send(
            f"Failed to fetch profile:\n```text\n{result.stderr[-1900:]}\n```"
        )
        return

    card_path = project_dir / "card.json"
    with card_path.open("r", encoding="utf-8") as f:
        card_data = __import__("json").load(f)
    profile_embed = discord.Embed(title="Mystic Endfield Profile picture")
    profile_embed.set_image(url=card_data["data"]["detail"]["base"]["avatarUrl"])
    await interaction.followup.send(embed=profile_embed)


client.run(token)
