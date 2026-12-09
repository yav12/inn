import hashlib
import hmac
import json
import time

class headers:
    """Headers for requests to the skport API."""
    # for authentication (get request to as.gryphline.com/user/info/v1/basic)
    skport_headers = { 
        "accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-site",
        "Origin": "https://game.skport.com",
        "Referer": "https://game.skport.com/",
    }

    # for authentication (post request to as.gryphline.com/user/oauth2/v2/grant)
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
        "x-osver": "Linux",
    }

    # for authentication (post request to zonai.skport.com/web/v1/user/auth/generate_cred_by_code)
    cred_headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Origin": "https://www.skport.com",
    "Referer": "https://www.skport.com/",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:163.0) Gecko/20100101 Firefox/163.0"
    }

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
        "sec-fetch-site": "same-site",
        "Origin": "https://game.skport.com",
        "Referer": "https://game.skport.com/",
        "sk-language": "zh-tw",
    }

    wiki_headers = {
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Content-Type": "application/json",
        "Origin": "https://wiki.skport.com",
        "Referer": "https://wiki.skport.com/",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-site",
        "sk-language": "en",
        "User-Agent": code_headers["User-Agent"],
    }


