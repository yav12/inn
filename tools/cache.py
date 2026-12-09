# checks the last time certain files were updated so you dont make useless requests

import os
from pathlib import Path
from time import time

project_dir = Path(__file__).resolve().parents[1]


def profile_check():
    """has the profile been updated in the last minute?"""
    try:
        return os.path.getmtime(project_dir / "cache" / "profile.json") > time() - 60
    except OSError:
        return False

def wiki():
    """has the wiki file been updated in the last hour?"""
    try:
        return os.path.getmtime(project_dir / "cache" / "wiki.json") > time() - 3600
    except OSError:
        return False