import argparse
import json
import sys
from banner import BANNER
from checks.public_profile import check_url

AUTHOR_NAME = "Shekem"
TEAM_NAME = "BHODT Team"
TIKTOK_HANDLE = "ghost.Hat_X"


def print_exit_footer(to_stderr: bool = False):
    stream = sys.stderr if to_stderr else sys.stdout
    lines = [
        "",
        "=" * 42,
        f"Created by : {AUTHOR_NAME}",
        f"Team       : {TEAM_NAME}",
        f"TikTok     : {TIKTOK_HANDLE}",
        "=" * 42,
    ]
    print("\n".join(lines), file=stream)


def main():
    parser = argparse.ArgumentParser(description="Basic public URL reachability check")
    parser.add_argument("--url", required=True, help="Public profile or page URL")
    parser.add_argument("--json", action="store_true", help="Print output as JSON")
    args = parser.parse_args()

    try:
        print(BANNER)
        result = check_url(args.url)

        if args.json:
            print(json.dumps(result, indent=2))
        else:
            for k, v in result.items():
                print(f"{k}: {v}")
    finally:
        print_exit_footer(to_stderr=args.json)


if __name__ == "__main__":
    main()
