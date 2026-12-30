import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

import json
from banner import show_banner
from checks.public_profile import check_url
from checks.tiktok_OSINT import get_tiktok_info


def main() -> None:
    show_banner()
    print("Select an option:")
    print("1. Web OSINT (Check URL reachability)")
    print("2. TikTok OSINT (Get user info)")

    choice = input("Enter choice (1 or 2): ").strip()

    if choice == '1':
        url = input("Enter target URL: ").strip()
        result = check_url(url)
        print(json.dumps(result, indent=4))

    elif choice == '2':
        username = input("Enter TikTok username: ").strip()
        result = get_tiktok(username)
        print(json.dumps(result, indent=4))

    else:
        print("Invalid choice. Exiting.")


if __name__ == "__main__":
    main()
