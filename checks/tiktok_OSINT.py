import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

import json


def get_tiktok(username: str) -> dict:
    # මෙතනට ඔබේ TikTok OSINT කෝඩ් එක දාන්න
    return {
        "username": username,
        "status": "checked",
    }
