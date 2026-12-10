import json
from pathlib import Path
from time import time
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

from . import authentication
from .headers import headers


project_dir = Path(__file__).resolve().parents[1]
load_dotenv(project_dir / ".env")


def wiki_request(
    session: requests.Session, salt: str, category: list[str] | str | None = None
) -> requests.Response:
    endpoint_path = "/web/v1/wiki/item/catalog"
    if isinstance(category, list):
        if not category or len(category) > 2:
            raise ValueError("category must contain a main type and optional subtype")
        params = {"typeMainId": category[0]}
        if len(category) == 2:
            params["typeSubId"] = category[1]
    elif isinstance(category, str):
        params = {"id": category}
        endpoint_path = "/web/v1/wiki/item/info"
    else:
        params = {"onlyOnline": "false"}
    signed_headers = authentication.sign_request(
        path=endpoint_path,
        salt=salt,
        body=urlencode(params),
    )
    signed_headers.pop("dId", None)
    return session.get(
        "https://zonai.skport.com" + endpoint_path,
        params=params,
        headers={
            **headers.wiki,
            **signed_headers,
        },
        timeout=30,
    )


def operator_list_fetch():
    """update the list of current operators and save it to cache"""

    session = requests.Session()
    _, salt = authentication.authenticate(session)
    operator_response = wiki_request(session, salt, category=["1"])
    operator_response.raise_for_status()

    output_path = project_dir / "cache" / "operators.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(operator_response.json(), file, ensure_ascii=False, indent=4)


def wiki_index_update() -> None:
    """Fetch the wiki catalog and save it to the cache directory."""

    output_path = project_dir / "cache" / "wiki.json"
    try:
        cache_mtime = output_path.stat().st_mtime
    except FileNotFoundError:
        pass
    else:
        if cache_mtime > time() - 36000:
            return

    session = requests.Session()
    _, salt = authentication.authenticate(session)
    wiki_response = wiki_request(session, salt)
    wiki_response.raise_for_status()

    wiki_data = wiki_response.json()
    if not isinstance(wiki_data, dict) or not isinstance(wiki_data.get("data"), dict):
        raise RuntimeError("wiki catalog response had an invalid data object")
    catalog = wiki_data["data"].get("catalog")
    if not isinstance(catalog, list) or not catalog:
        raise RuntimeError("wiki catalog response contained no entries")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(wiki_data, file, ensure_ascii=False, indent=4)

    return


def wikifetch(item_id: str) -> None:
    """Fetches wiki details for an item ID."""

    # check if the wiki data was refreshed in the last hour
    output_path = project_dir / "cache" / f"{item_id}.json"
    try:
        cache_mtime = output_path.stat().st_mtime
    except FileNotFoundError:
        pass
    else:
        if cache_mtime > time() - 36000:
            return

    # make the request
    session = requests.Session()
    _, salt = authentication.authenticate(session)
    wiki_response = wiki_request(session, salt, category=item_id)
    wiki_response.raise_for_status()

    # save to cache
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(wiki_response.json(), file, ensure_ascii=False, indent=4)