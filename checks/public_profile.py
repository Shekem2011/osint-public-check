import json
from urllib.error import URLError, HTTPError

def check_url(url: str) -> dict:
    safe_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SearchBot/2.0"
    }
    try:
        req = urllib.request.Request(url, headers=safe_headers)
        with urllib.request.urlopen(req, timeout=10) as response:
            return {
                "url": url,
                "status": "online",
                "status_code": response.status,
                "reachable": True
            }
    except HTTPError as e:
        return {
            "url": url,
            "status": "error",
            "status_code": e.code,
            "reachable": False,
            "error_detail": str(e)
        }
    except URLError as e:
        return {
            "url": url,
            "status": "error",
            "status_code": None,
            "reachable": False,
            "error_detail": str(e.reason)
        }
    except Exception as e:
        return {
            "url": url,
            "status": "error",
            "status_code": None,
            "reachable": False,
            "error_detail": str(e)
        }
