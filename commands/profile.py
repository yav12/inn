import json
import pathlib
import dotenv

from tools import profilefetch

import discord

dotenv.load_dotenv(dotenv.find_dotenv())

@discord.app_commands.command()
async def profile(interaction: discord.Interaction):
    """Fetches the Endfield profile card."""
    await interaction.response.defer(thinking=True)

    # get the user's profile (currently only does mine because idk how to save other peoples stuff)
    profilefetch.profilefetch() # should probably change the profile fetch to accept the user id with user as a parameter
    
    #should also have a way to remember the user's ingame uid, this is mine for now
    uid = dotenv.get_key(dotenv.find_dotenv(), "ENDFIELD_UID")
    
    project_dir = pathlib.Path(__file__).resolve().parent.parent
    card_path = project_dir / "cache" / f"{uid}.json"
    with card_path.open("r", encoding="utf-8") as f:
        card_data = json.load(f)
    profile_embed = discord.Embed(title=f"{card_data['data']['detail']['base']['name']}'s Endfield Profile picture")
    profile_embed.set_image(url=card_data["data"]["detail"]["base"]["avatarUrl"])
    await interaction.followup.send(embed=profile_embed)
