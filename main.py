import json
import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from banner import show_banner
from checks.ip_scanner import get_ip_info
from checks.tiktok_OSINT import get_tiktok_info
from checks.web_osint import check_url

def print_outro() -> None:
    print("\n" + "=" * 45)
    print("TOOL OWNER: Ghost Hat X")
    print("TEAM OWNER: Black Hat MRX")
    print("TikTok: ghost.hat_x")
    print("Thanks for using this tool, Byeee ...")
    print("=" * 45)


def main() -> None:
    while True:
        show_banner()
        print("Select an option:")
        print("1. Web OSINT (Check URL reachability)")
        print("2. TikTok OSINT (Get user info)")
        print("3. IP Scanning (Lookup IP location)")
        print("4. Exit")

        choice = input("\nEnter choice (1, 2, 3, or 4): ").strip()

        if choice == "1":
            url = input("Enter target URL: ").strip()
            result = check_url(url)
            print(json.dumps(result, indent=4, ensure_ascii=False))
            input("\nPress Enter to continue...")
        elif choice == "2":
            username = input("Enter TikTok username: ").strip()
            result = get_tiktok_info(username)
            if isinstance(result, dict) and "error" in result:
                print(json.dumps(result, indent=4, ensure_ascii=False))
            input("\nPress Enter to continue...")
        elif choice == "3":
            ip = input("Enter IP address: ").strip()
            get_ip_info(ip)
            input("\nPress Enter to continue...")
        elif choice == "4":
            print_outro()
            sys.exit(0)
        else:
            print("\nInvalid choice! Please select 1, 2, 3, or 4.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()
