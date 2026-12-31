import sys
import requests


def get_ip_info(ip_address: str) -> None:
    try:
        url = f"http://ip-api.com/json/{ip_address}?fields=status,message,country,city,query,isp"
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get("status") == "fail":
            print(f"\n[!] Error: {data.get('message')}")
            return

        print("\n" + "=" * 40)
        print("          IP GEOLOCATION RESULT           ")
        print("=" * 40)
        print(f"{'Field':<15}: {data.get('query')}")
        print(f"{'Country':<15}: {data.get('country')}")
        print(f"{'City':<15}: {data.get('city')}")
        print(f"{'ISP':<15}: {data.get('isp')}")
        print("=" * 40 + "\n")

    except requests.exceptions.RequestException as e:
        print(f"\n[!] Connection error: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        get_ip_info(sys.argv[1])
    else:
        ip = input("Enter IP address: ").strip()
        get_ip_info(ip)
