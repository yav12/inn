import discord


class wiki_list(discord.Enum):
    OPERATORS = "Operators"
    WEAPONS = "Weapons"
    ITEM_FILES = "Item Files"
    FACILITIES = "Facilities"
    GEAR = "Gear"
    THREATS = "Threats"

@discord.app_commands.command()
async def wiki(interaction: discord.Interaction, action: wiki_list):
    return await interaction.response.send_message(f"Selected action: {action.value}")
