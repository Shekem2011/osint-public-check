import json
import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from banner import show_banner
from checks.public_profile import check_url
from checks.tiktok_OSINT import get_tiktok_info


def main() -> None:
    show_banner()
    print("Select an option:")
    print("1. Web OSINT (Check URL reachability)")
    print("2. TikTok OSINT (Get user info)")
    print("3. Exit")

    choice = input("Enter choice (1, 2, or 3): ").strip()

    if choice == "1":
        url = input("Enter target URL: ").strip()
        result = check_url(url)
        print(json.dumps(result, indent=4))
    elif choice == "2":
        username = input("Enter TikTok username: ").strip()
        get_tiktok_info(username)
    elif choice == "3":
        print("\n" + "=" * 35)
        print("Owner: Ghost Hat X")
        print("Team: BHODT Team")
        print("TikTok: ghost.hat_x")
        print("Thanks for using this tool, Byeee ...")
        print("=" * 35)
        sys.exit()
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
