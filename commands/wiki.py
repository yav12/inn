import asyncio
import logging

import discord
import requests

from tools.wikifetch import wikifetch

logger = logging.getLogger(__name__)


class wiki_list(discord.Enum):
    Operators = "Operators"
    Weapons = "Weapons"
    Items = "Items"
    Facilities = "Facilities"
    Gear = "Gear"
    Threats = "Threats"

@discord.app_commands.command()
async def wiki(interaction: discord.Interaction, category: wiki_list):
    """Fetches the wiki data for the selected category."""
    await interaction.response.defer(thinking=True)

    try:
        await asyncio.to_thread(wikifetch)
    except (
        OSError,
        KeyError,
        ValueError,
        RuntimeError,
        requests.RequestException,
    ):
        logger.exception("Failed to fetch wiki data")
        await interaction.followup.send("Failed to fetch wiki data. Check the bot logs.")
        return

    await interaction.followup.send(f"Fetched wiki data for {category.value}.")
