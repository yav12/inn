import requests
import json
import hmac
import hashlib
import os

from time import time
from . headers import headers

# different post request information
# all this needs to be changed to not my token at some point

def authenticate(session: requests.Session, login_required: bool = True, token: str | None = None):
    """get the required signing information for post reqests to skport api"""
    
    account_token = token or os.environ["SKPORT_ACCOUNT_TOKEN"]
    
    #check if its a valid token
    valid = session.get(
        f"https://as.gryphline.com/user/info/v1/basic?token={account_token}", headers=headers.skport)
    if valid.status_code != 200:
        if login_required:
            raise ValueError("Invalid token, please check your .env file")
        else:
            return str(None), str(None)
    
    # get oauth2 code
    code = session.post("https://as.gryphline.com/user/oauth2/v2/grant", json={
        "token": account_token,
        "appCode": "6eb76d4e13aa36e6",
        "type": 0}, headers=headers.code)
    
    # use code to get cred
    cred_response = session.post(
        "https://zonai.skport.com/web/v1/user/auth/generate_cred_by_code",
        headers=headers.cred,
        json={
            "kind": 1,
            "code": code.json()["data"]["code"],
        },
        timeout=30)
    cred = cred_response.json()["data"]["cred"]
    # do a magical refresh
    refresh_response = session.get(
        "https://zonai.skport.com/web/v1/auth/refresh",
        headers={
            **headers.cred,
            "cred": cred,
        },
        timeout=30
    )
    salt = refresh_response.json()["data"]["token"]
    return cred, salt


# ai wrote this so idrk how it works but it does
def sign_request(path: str, salt: str, body: str = "") -> dict[str, str]:
    timestamp = str(int(time()))
    header_json = {
        "platform": "3",
        "timestamp": timestamp,
        "dId": "",
        "vName": "1.0.0",
    }
    header_json_text = json.dumps(
        header_json,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    signing_text = path + body + timestamp + header_json_text
    hmac_hex = hmac.new(
        salt.encode("utf-8"),
        signing_text.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return {
        **header_json,
        "sign": hashlib.md5(hmac_hex.encode("ascii")).hexdigest(),
    }
