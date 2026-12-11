# source wiki information from warfarin.wiki
from time import time
import json
import requests
from pathlib import Path
from typing import TypeAlias

# something to make pylance not kill itself over type errors 
JsonValue: TypeAlias = (
    str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
)
GraphNode: TypeAlias = str | int | float | bool | None | list[int] | dict[str, int]


cache_dir = Path(__file__).resolve().parents[1] / "cache"
cache_dir.mkdir(exist_ok=True)

def fetch_operator_list():
    """get the list of operators and save to cache"""
    # checks if the operator list has been retrieved in the past day
    if (cache_dir / "operators.json").exists():
        if (cache_dir / "operators.json").stat().st_mtime > time() - 86400:
            pass
    else: 
        response = requests.get(f"https://warfarin.wiki/en/operators.data")
        if response.status_code != 200:
            print("Failed to fetch operator list data")
        data = decode(response.json())
        (cache_dir / "operators.json").write_text(json.dumps(response.json(), ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
        
    # turns the operator list into ordered pairs
    raw = json.loads((cache_dir / "operators.json").read_text(encoding="utf-8"))
    print("did something")
    processing = []
    for item in raw:
        if not isinstance(item, str):
            continue
        else:
            processing.append(item)
    
    
    # remove uselss things in the list
    for index, char in enumerate(processing):
        if char[0:4] != "chr_":
            continue
        else:
            if processing[index-1][0:2].lower() != processing[index+1][0:2].lower():
                processing.pop(index+1)
                processing.pop(index-1)
    # make a list of all the names
    names = []
    for index, char in enumerate(processing):
        if char[0:4] != "chr_":
            continue
        names.append([char, processing[index-1], processing[index+1]])
    
    #save to file
    (cache_dir / "operator_list.json").write_text(json.dumps(names, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    return

def fetch_operator(operator_name: str) -> str | None:
    """get the requested operator wiki page and save tables to cache. returns operator id"""
    response = requests.get(f"https://warfarin.wiki/en/operators/{operator_name.lower()}.data")
    if response.status_code != 200:
        print(f"Failed to fetch data for operator: {operator_name}")
        return
    output_path = cache_dir / f"{operator_name}"
    output_path.write_text(json.dumps(response.json()))
    
    table_extract(response.json())
    return

def table_extract(nodes: list[GraphNode]) -> None:
    """retrieve tables from the wiki page"""

    data = decode(nodes)
    response_data = object_at_path(
        data,
        "routes/$lang.operators.$slug",
        "data",
        "response",
        "data",
    )
    # get and use the character id
    character_table = object_at_path(response_data, "characterTable")
    character_id = character_table["charId"]
    character_path = cache_dir / f"{character_id}"
    character_path.mkdir(exist_ok=True)
    # save each kind of thing to file in cache
    table_files = {
        "CharacterTable.json": "characterTable",
        "CharGrowthTable.json": "charGrowthTable",
        "CharacterPotentialTable.json": "characterPotentialTable",
        "PotentialTalentEffectTable.json": "potentialTalentEffectTable",
        "SkillPatchTable.json": "skillPatchTable",
        "SpaceshipCharSkillTable.json": "spaceshipCharSkillTable",
        "SpaceshipSkillTable.json": "spaceshipSkillTable",
        "CharWpnRecommendTable.json": "charWpnRecommendTable",
        "CharacterTagTable.json": "charTagTable",
        "CharacterTagDesTable.json": "charTagDesTable",
    }
    for filename, table_key in table_files.items():
        table = response_data[table_key]
        (character_path / filename).write_text(
            json.dumps(table, ensure_ascii=False, indent=4) + "\n",
            encoding="utf-8",
        )
    
def operator_image(operator_id: str) -> str:
    """reutrns a url to the operator image"""

    return f"https://assets.warfarin.wiki/v5/characterportrait/{operator_id}.png"

# code ai wrote and i only kind of understand

def decode(nodes: list[GraphNode]) -> JsonValue:
    cache: dict[int, JsonValue] = {}

    def resolve(ref: int) -> JsonValue:
        # The route format uses negative references for null-like values.
        if ref < 0:
            return None
        if ref in cache:
            return cache[ref]

        node = nodes[ref]

        if isinstance(node, dict):
            result = {}
            cache[ref] = result
            for key_ref, value_ref in node.items():
                key = resolve(int(key_ref[1:]))
                if not isinstance(key, str):
                    raise TypeError("Serialized object key did not resolve to a string")
                result[key] = resolve(value_ref)
            return result

        if isinstance(node, list):
            result = []
            cache[ref] = result
            result.extend(resolve(item_ref) for item_ref in node)
            return result

        return node

    return resolve(0)

def object_at_path(value: JsonValue, *path: str) -> dict[str, JsonValue]:
    for key in path:
        if not isinstance(value, dict):
            raise TypeError(f"Expected an object before {key!r}")
        value = value[key]
    if not isinstance(value, dict):
        raise TypeError(f"Expected an object at {'.'.join(path)}")
    return value

