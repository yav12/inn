import hashlib
import hmac
import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

session = requests.Session()

skport_headers = {
                "accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
                "sec-fetch-dest": "empty",
                "sec-fetch-mode": "cors",
                "sec-fetch-site": "same-site",
                "Origin": "https://game.skport.com",
                "Referer": "https://game.skport.com/",
}


code_headers = {
    "Accept": "application/json",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
    "Content-Length": "74",
    "Content-Type": "application/json",
    "Host": "as.gryphline.com",
    "Origin": "https://www.skport.com",
    "Priority": "i",
    "Referer": "https://www.skport.com/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "cross-site",
    "TE": "trailers",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:163.0) Gecko/20100101 Firefox/163.0",
    "x-appcode": "6eb76d4e13aa36e6",
    "x-deviceid": "4f602f74a530efd12f97e8aac5c4717a",
    "x-devicemodel": "Firefox",
    "x-devicetype": "7",
    "x-language": "en-us",
    "x-osver": "Linux"
}


# check validity of token
valid = session.get(f"https://as.gryphline.com/user/info/v1/basic?token={os.environ['SKPORT_ACCOUNT_TOKEN']}", headers=skport_headers)

print("valid: ", valid.status_code)

# recieve some kinda code
code_payload = {
    "token": os.environ["SKPORT_ACCOUNT_TOKEN"],
    "appCode": "6eb76d4e13aa36e6",
    "type": 0}

code = session.post("https://as.gryphline.com/user/oauth2/v2/grant", json=code_payload, headers=code_headers)

print("code: ", code.status_code)
print(code.json())

#use code to make credentials or something

cred_headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Origin": "https://www.skport.com",
    "Referer": "https://www.skport.com/",
    "User-Agent": code_headers["User-Agent"],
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

common_headers = {
    "Content-Type": "application/json",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/145.0.0.0 Safari/537.36"
    ),
    "sec-ch-ua": '"Google Chrome";v="145", "Not-A.Brand";v="99"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-site",  # becomes cross-site for Gryphline domains
    "Origin": "https://game.skport.com",
    "Referer": "https://game.skport.com/",
    "sk-language": "zh-tw",  # Gryphline domains use x-language: zh-tw instead
}


def compact_json(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def sign_request(path: str, salt: str, body: str = ""):
    timestamp = str(int(time.time()))

    header_json = {
        "platform": "3",
        "timestamp": timestamp,
        "dId": code_headers["x-deviceid"],
        "vName": "1.0.0",
    }

    header_json_text = compact_json(header_json)

    signing_text = path + body + timestamp + header_json_text

    hmac_hex = hmac.new(
        salt.encode("utf-8"),
        signing_text.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    sign = hashlib.md5(hmac_hex.encode("ascii")).hexdigest()

    return {
        "platform": header_json["platform"],
        "timestamp": timestamp,
        "dId": header_json["dId"],
        "vName": header_json["vName"],
        "sign": sign,
    }


cred = cred_response.json()["data"]["cred"]
salt = salt_response.json()["data"]["token"]

path = "/api/v1/game/player/binding"

signed_headers = sign_request(
    path=path,
    salt=salt,
)

binding_response = session.get(
    "https://zonai.skport.com" + path,
    headers={
        **common_headers,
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
    binding_response.json()["data"]["list"][0]["bindingList"][0]["defaultRole"]["roleId"],
    "serverId":
    binding_response.json()["data"]["list"][0]["bindingList"][0]["defaultRole"]["serverId"],
}

role_id = binding_response.json()["data"]["list"][0]["bindingList"][0]["defaultRole"]["roleId"]
server_id = binding_response.json()["data"]["list"][0]["bindingList"][0]["defaultRole"]["serverId"]

# The V2 signature for this GET includes the exact query-string body.
card_query = f"roleId={role_id}&serverId={server_id}"
card_signed_headers = sign_request(
    path=card_path,
    salt=salt,
    body=card_query,
)

card_response = session.get(
    "https://zonai.skport.com" + card_path,
    params=card_params,
    headers={
        **common_headers,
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
json.dump(card_response.json(), open(Path(__file__).resolve().parent / "card.json", "w"), ensure_ascii=False, indent=4)
pass