import json
import os
from pathlib import Path
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

from .headers import headers
from . import cache

project_dir = Path(__file__).resolve().parents[1]
load_dotenv(project_dir / ".env")


def _response_field(response: requests.Response, field: str, endpoint: str) -> str:
    response.raise_for_status()
    try:
        value = response.json()["data"][field]
    except (KeyError, TypeError) as exc:
        raise RuntimeError(f"{endpoint} response did not contain data.{field}") from exc
    if not isinstance(value, str) or not value:
        raise RuntimeError(f"{endpoint} returned an invalid data.{field}")
    return value


def _refresh_salt(session: requests.Session, cred: str) -> str:
    response = session.get(
        "https://zonai.skport.com/web/v1/auth/refresh",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Origin": "https://www.skport.com",
            "Referer": "https://www.skport.com/",
            "User-Agent": headers.code_headers["User-Agent"],
            "cred": cred,
        },
        timeout=30,
    )
    return _response_field(response, "token", "salt refresh")


def _request_wiki_catalog(
    session: requests.Session, salt: str
) -> requests.Response:
    endpoint_path = "/web/v1/wiki/item/catalog"
    params = {"onlyOnline": "false"}
    signed_headers = headers.sign_request(
        path=endpoint_path,
        salt=salt,
        body=urlencode(params),
    )
    del signed_headers["dId"]
    return session.get(
        "https://zonai.skport.com" + endpoint_path,
        params=params,
        headers={
            **headers.wiki_headers,
            **signed_headers,
        },
        timeout=30,
    )


def wikifetch():
    """Fetch the wiki catalog and save it to the project root."""

    # check if the wiki was refreshed in the last hour
    if cache.wiki():
        return

    session = requests.Session()

    grant_response = session.post(
        "https://as.gryphline.com/user/oauth2/v2/grant",
        json={
            "token": os.environ["SKPORT_ACCOUNT_TOKEN"],
            "appCode": "6eb76d4e13aa36e6",
            "type": 0,
        },
        headers=headers.code_headers,
        timeout=30,
    )
    code = _response_field(grant_response, "code", "grant")

    cred_response = session.post(
        "https://zonai.skport.com/web/v1/user/auth/generate_cred_by_code",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Origin": "https://www.skport.com",
            "Referer": "https://www.skport.com/",
            "User-Agent": headers.code_headers["User-Agent"],
        },
        json={"kind": 1, "code": code},
        timeout=30,
    )
    cred = _response_field(cred_response, "cred", "credential")

    salt = _refresh_salt(session, cred)
    wiki_response = _request_wiki_catalog(session, salt)
    if wiki_response.status_code == 401:
        salt = _refresh_salt(session, cred)
        wiki_response = _request_wiki_catalog(session, salt)
    wiki_response.raise_for_status()

    wiki_data = wiki_response.json()
    if not isinstance(wiki_data, dict) or not isinstance(wiki_data.get("data"), dict):
        raise RuntimeError("wiki catalog response had an invalid data object")
    catalog = wiki_data["data"].get("catalog")
    if not isinstance(catalog, list) or not catalog:
        raise RuntimeError("wiki catalog response contained no entries")

    output_path = project_dir /"cache" / "wiki.json"
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(wiki_data, file, ensure_ascii=False, indent=4)

    return 0

def operatorfetch():
    """update the list of current operators and save it to cache"""
    