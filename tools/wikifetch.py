import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

from . import headers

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


def wikifetch() -> int:
    """Fetch the wiki catalog and save it to the project root."""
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

    refresh_response = session.get(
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
    salt = _response_field(refresh_response, "token", "salt refresh")

    wiki_endpoint_path = "/web/v1/wiki/item/catalog"
    signed_headers = headers.sign_request(path=wiki_endpoint_path, salt=salt)
    wiki_response = session.get(
        "https://zonai.skport.com" + wiki_endpoint_path,
        headers={
            **headers.common_headers,
            **signed_headers,
            "cred": cred,
        },
        timeout=30,
    )
    wiki_response.raise_for_status()

    output_path = project_dir / "wiki.json"
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(wiki_response.json(), file, ensure_ascii=False, indent=4)

    return 0
