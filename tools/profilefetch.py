import json
from pathlib import Path

import requests

from tools import authentication, cache
from tools.headers import headers


project_dir = Path(__file__).resolve().parents[1]


def profilefetch():
    """retrieve the user's endfield profile and save it to cache"""

    # check if the profile was refreshed in the last minute
    if cache.profile_check():
        return
    # request the server ids
    session = requests.Session()
    cred, salt = authentication.authenticate(session)
    role_list = session.get(
        "https://zonai.skport.com/api/v1/game/player/binding",
        headers={
            **headers.common,
            **authentication.sign_request(
                path="/api/v1/game/player/binding",
                salt=salt,
            ),
            "cred": cred,
        },
        timeout=30,
    )
    role_id = role_list.json()["data"]["list"][0]["bindingList"][0]["defaultRole"]["roleId"]
    server_id = role_list.json()["data"]["list"][0]["bindingList"][0]["defaultRole"]["serverId"]

    # get the actual profile
    profile = session.get(
        "https://zonai.skport.com/api/v1/game/endfield/card/detail",
        params={
            "roleId": role_id,
            "serverId": server_id,
        },
        headers={
            **headers.common,
            **authentication.sign_request(
                path="/api/v1/game/endfield/card/detail",
                salt=salt,
                body=f"roleId={role_id}&serverId={server_id}",
            ),
            "cred": cred,
            "sk-game-role": f"3_{role_id}_{server_id}",
        },
        timeout=30)
    # kill yourself if the request failed
    profile.raise_for_status()
    
    # save to cache
    profile_path = project_dir / "cache" / \
        f"{profile.json()['data']['detail']['base']['roleId']}.json"
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    with profile_path.open("w", encoding="utf-8") as profile_file:
        json.dump(profile.json(), profile_file, ensure_ascii=False, indent=4)
    return
