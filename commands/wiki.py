import json

import discord
import requests

import tools.wikifetch as wikifetch

class wiki_list(discord.Enum):
    Operators = "Operators"
    Weapons = "Weapons"
    Items = "Items"
    Facilities = "Facilities"
    Gear = "Gear"
    Threats = "Threats"

# async def operator_autocomplete(interaction: discord.Interaction, current: str):
#     """Autocomplete function for the operator list."""
#     try:
#         wikifetch.wiki_index_update()
#     except (
#         OSError,
#         KeyError,
#         ValueError,
#         RuntimeError,
#         requests.RequestException,
#     ):
#         logger.exception("Failed to fetch wiki data")
#         return []

#     # Load the operator data from the cache
#     project_dir = wikifetch.project_dir
#     operator_path = project_dir / "cache" / "operators.json"
#     try:
#         with operator_path.open("r", encoding="utf-8") as f:
#             operator_data = f.read()
#     except OSError:
#         logger.exception("Failed to read operator data from cache")
#         return []

#     # Filter the operators based on the current input
#     filtered_operators = [
#         op for op in operator_data if current.lower() in op["name"].lower()
#     ]

#     # Return the filtered operators as a list of choices
#     return [
#         discord.app_commands.Choice(name=op["name"], value=op["id"])
#         for op in filtered_operators
#     ][:25]  # Limit to 25 choices


@discord.app_commands.command()
async def wiki(interaction: discord.Interaction, category: wiki_list, query: str):
    """Fetches the wiki data for the selected category."""
    await interaction.response.defer(thinking=True)

    try:
        wikifetch.fetch_operator_list()
    except (
        OSError,
        KeyError,
        ValueError,
        RuntimeError,
        requests.RequestException,
    ):
        await interaction.followup.send("Failed to fetch wiki data.")
        return

    if category == wiki_list.Operators:
        operator_list = json.loads((wikifetch.cache_dir / "operator_list.json").read_text(encoding="utf-8"))
        
        #check if the query matches any operator
        matching_operator = [op for op in operator_list if query.lower() in op[2].lower()]
        if not matching_operator:
            await interaction.followup.send("No matching operators found.")
            return
        operator_id = matching_operator[0][0]
        embed = operator_embed(operator_id)
        await interaction.followup.send(embed=embed)
        

def operator_embed(operator_id: str) -> discord.Embed:
    """embed builder for chosen operator"""
    
    operator_name = lookup_operator(operator_id)
    embed = discord.Embed(title=operator_name, color=discord.Color.blue())

    illustration_url = wikifetch.operator_image(operator_id)
    embed.set_image(url=illustration_url)
    return embed

def lookup_operator(id: str) -> str:
    operator_list = json.loads((wikifetch.cache_dir / "operator_list.json").read_text(encoding="utf-8"))
    matching_operator = [op for op in operator_list if id in op[0]]
    if not matching_operator:
        return ""
    return matching_operator[0][2]