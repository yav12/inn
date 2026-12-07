from pathlib import Path

import discord

# a magnificent image of our glorious endministrator
@discord.app_commands.command()
async def endmin(interaction: discord.Interaction):
    """Shows a picture of endmin"""
    image_path = (
        Path(__file__).resolve().parents[1]
        / "assets/operator/F_Endministrator_Splash.png"
    )
    endmin_embed = discord.Embed(
        title="Endmin",
        description="A picture of endmin",
        color=discord.Color.yellow(),
    )
    endmin_embed.set_image(url="attachment://endmin.png")

    with image_path.open("rb") as image:
        picture = discord.File(image, filename="endmin.png")
        await interaction.response.send_message(embed=endmin_embed, file=picture)
