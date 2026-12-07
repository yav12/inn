import json
import os
import requests

from pathlib import Path
from dotenv import load_dotenv

if __package__:
    from . import headers
else:
    import headers

project_dir = Path(__file__).resolve().parents[1]
load_dotenv(project_dir / ".env")

session = requests.Session()

# check validity of token
valid = session.get(
    f"https://as.gryphline.com/user/info/v1/basic?token={os.environ['SKPORT_ACCOUNT_TOKEN']}", headers=headers.skport_headers)

print("valid: ", valid.status_code)

# recieve some kinda code
code_payload = {
    "token": os.environ["SKPORT_ACCOUNT_TOKEN"],
    "appCode": "6eb76d4e13aa36e6",
    "type": 0}

code = session.post("https://as.gryphline.com/user/oauth2/v2/grant",
                    json=code_payload, headers=headers.code_headers)

print("code: ", code.status_code)
print(code.json())

# use code to make credentials or something

cred_headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Origin": "https://www.skport.com",
    "Referer": "https://www.skport.com/",
    "User-Agent": headers.code_headers["User-Agent"],
}

cred_response = session.post(
    "https://zonai.skport.com/web/v1/user/auth/generate_cred_by_code",
    headers=cred_headers,
    json={
        "kind": 1,
        "code": code.json()["data"]["code"],
    },
    timeout=30,
)

print("cred:", cred_response.status_code)
print(cred_response.text)

# refresh the code to get a salt for signing

refresh_headers = {
    **cred_headers,
    "cred": cred_response.json()["data"]["cred"],
}

salt_response = session.get(
    "https://zonai.skport.com/web/v1/auth/refresh",
    headers=refresh_headers,
    timeout=30
)
print("salt:", salt_response.status_code)
print(salt_response.text)

cred = cred_response.json()["data"]["cred"]
salt = salt_response.json()["data"]["token"]

path = "/api/v1/game/player/binding"

signed_headers = headers.sign_request(
    path=path,
    salt=salt,
)

binding_response = session.get(
    "https://zonai.skport.com" + path,
    headers={
        **headers.common_headers,
        **signed_headers,
        "cred": cred,
    },
    timeout=30,
)

print(binding_response.status_code)
print(binding_response.text)
binding_response.raise_for_status()
print(binding_response.json())

# Extract the role and server IDs returned by the binding endpoint
binding_data = binding_response.json()

# Request the Endfield player card
card_path = "/api/v1/game/endfield/card/detail"

card_params = {
    "roleId":
    binding_response.json()[
        "data"]["list"][0]["bindingList"][0]["defaultRole"]["roleId"],
    "serverId":
    binding_response.json()[
        "data"]["list"][0]["bindingList"][0]["defaultRole"]["serverId"],
}

role_id = binding_response.json(
)["data"]["list"][0]["bindingList"][0]["defaultRole"]["roleId"]
server_id = binding_response.json(
)["data"]["list"][0]["bindingList"][0]["defaultRole"]["serverId"]

# The V2 signature for this GET includes the exact query-string body.
card_query = f"roleId={role_id}&serverId={server_id}"
card_signed_headers = headers.sign_request(
    path=card_path,
    salt=salt,
    body=card_query,
)

card_response = session.get(
    "https://zonai.skport.com" + card_path,
    params=card_params,
    headers={
        **headers.common_headers,
        **card_signed_headers,
        "cred": cred,
        "sk-game-role": f"3_{role_id}_{server_id}",
    },
    timeout=30,
)

print("card:", card_response.status_code)
print(card_response.text)

card_response.raise_for_status()
print(card_response.json())
with (project_dir / "card.json").open("w", encoding="utf-8") as card_file:
    json.dump(card_response.json(), card_file, ensure_ascii=False, indent=4)

