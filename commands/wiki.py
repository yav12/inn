import json
import logging

import discord
import requests

import tools.wikifetch as wikifetch
logger = logging.getLogger(__name__)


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
        wikifetch.wiki_index_update()
        if category == wiki_list.Operators:
            wikifetch.operator_list_fetch()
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

    if category == wiki_list.Operators:
        # find the operator id
        operator_id = find_operator(query)

        # if the operator was found, fetch the data
        if operator_id is not None:
            try:
                wikifetch.wikifetch(operator_id)
            except (
                OSError,
                KeyError,
                ValueError,
                RuntimeError,
                requests.RequestException,
            ):
                logger.exception("Failed to fetch operator data")
                await interaction.followup.send("Failed to fetch operator data. Check the bot logs.")
                return
        else:
            return await interaction.followup.send(f"Operator not found.")


        return await interaction.followup.send(embed=operator_embed(operator_id))
    return await interaction.followup.send(f"Category {category.value} is not yet implemented.")

def find_operator(operator: str) -> str | None:
    """Finds the operator ID for the given operator name."""
    project_dir = wikifetch.project_dir
    operator_path = project_dir / "cache" / "operators.json"
    try:
        with operator_path.open("r", encoding="utf-8") as f:
            operator_data = json.load(f)
    except (OSError, json.JSONDecodeError):
        logger.exception("Failed to read operator data from cache")
        return None

    data = operator_data.get("data")
    if not isinstance(data, dict):
        return None
    catalog = data.get("catalog")
    if not isinstance(catalog, list):
        return None

    operator_name = operator.strip().casefold()
    for main_type in catalog:
        if not isinstance(main_type, dict):
            continue
        sub_types = main_type.get("typeSub")
        if not isinstance(sub_types, list):
            continue
        for sub_type in sub_types:
            if not isinstance(sub_type, dict):
                continue
            if not isinstance(sub_type.get("name"), str):
                continue
            if sub_type["name"].casefold() != "operators":
                continue
            items = sub_type.get("items")
            if not isinstance(items, list):
                continue
            for item in items:
                if (
                    isinstance(item, dict)
                    and isinstance(item.get("name"), str)
                    and item["name"].strip().casefold() == operator_name
                ):
                    item_id = item.get("itemId")
                    return str(item_id) if item_id is not None else None
    return None

def operator_embed(operator_id: str) -> discord.Embed:
    """embed builder for chosen operator"""
    
    embed = discord.Embed(title=f"Operator {operator_id}", color=discord.Color.blue())
    
    project_dir = wikifetch.project_dir
    operator_path = project_dir / "cache" / f"{operator_id}.json"
    try:
        with operator_path.open("r", encoding="utf-8") as f:
            operator_data = json.load(f)
    except (OSError, json.JSONDecodeError):
        logger.exception("Failed to read operator data from cache")
        return embed

    data = operator_data.get("data")
    if not isinstance(data, dict):
        return embed
    item = data.get("item")
    if not isinstance(item, dict):
        return embed
    document = item.get("document")
    if not isinstance(document, dict):
        return embed
    extra_info = document.get("extraInfo")
    if not isinstance(extra_info, dict):
        return embed
    illustration_url = extra_info.get("illustration")
    if not isinstance(illustration_url, str):
        return embed

    
    embed.set_image(url=illustration_url)
    return embed