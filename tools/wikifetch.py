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


def _request_wiki_catalog(
    session: requests.Session, salt: str
) -> requests.Response:
    endpoint_path = "/web/v1/wiki/item/catalog"
    params = {"onlyOnline": "false"}
    signed_headers = authentication.sign_request(
        path=endpoint_path,
        salt=salt,
        body=urlencode(params),
    )
    return session.get(
        "https://zonai.skport.com" + endpoint_path,
        params=params,
        headers={
            **headers.wiki,
            **signed_headers,
        },
        timeout=30,
    )


def operatorfetch():
    """update the list of current operators and save it to cache"""

    session = requests.Session()
    _, salt = authentication.authenticate(session)

def wikifetch() -> None:
    """Fetch the wiki catalog and save it to the cache directory."""

    output_path = project_dir / "cache" / "wiki.json"
    try:
        cache_mtime = output_path.stat().st_mtime
    except FileNotFoundError:
        pass
    else:
        if cache_mtime > time() - 3600:
            return

    session = requests.Session()
    _, salt = authentication.authenticate(session)
    wiki_response = _request_wiki_catalog(session, salt)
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


