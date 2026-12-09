# checks the last time certain files were updated so you dont make useless requests

import os
from time import time

def card():
    """has the card been updated in the last minute?"""
    return os.path.getmtime("card.json") > time() - 60

def wiki():
    """has the wiki file been updated in the last hour?"""
    return os.path.getmtime("wiki.json") > time() - 3600