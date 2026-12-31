from urllib.error import HTTPError, URLError
import urllib.request


def check_url(url: str) -> dict:
  url = url.strip()
  if not url.startswith(("http://", "https://")):
    url = "https://" + url

  safe_headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
          " (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
      )
  }

  try:
    req = urllib.request.Request(url, headers=safe_headers)
    with urllib.request.urlopen(req, timeout=10) as response:
      return {
          "url": url,
          "status": "online",
          "status_code": response.status,
          "reachable": True,
      }
  except HTTPError as e:
    return {
        "url": url,
        "status": "error",
        "status_code": e.code,
        "reachable": False,
        "error_detail": str(e),
    }
  except URLError as e:
    return {
        "url": url,
        "status": "error",
        "status_code": None,
        "reachable": False,
        "error_detail": str(e.reason),
    }
  except Exception as e:
    return {
        "url": url,
        "status": "error",
        "status_code": None,
        "reachable": False,
        "error_detail": str(e),
    }
