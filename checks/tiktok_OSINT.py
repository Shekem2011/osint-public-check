import argparse
import importlib.metadata
import json
import re
import subprocess
import sys
import urllib.parse


def install_requires(package: str) -> None:
    try:
        importlib.metadata.distribution(package)
    except importlib.metadata.PackageNotFoundError:
        print(f"{package} නැත, එය ස්ථාපනය කෙරේ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])


# අවශ්‍ය පැකේජ පරීක්ෂා කිරීම
install_requires("requests")
install_requires("beautifulsoup4")
install_requires("pyfiglet")

from bs4 import BeautifulSoup
import pyfiglet
import requests

# ANSI වර්ණ කේත
GREEN = "\033[92m"
WHITE = "\033[97m"
RESET = "\033[0m"


def print_ascii_art() -> None:
    ascii_art = pyfiglet.figlet_format("Tik Tok", font="standard")
    print(f"{GREEN}{ascii_art}{RESET}")


def print_box(title: str, lines: list[str], width: int = 65) -> None:
    print(f"{WHITE}{'+' + '-' * (width - 2) + '+'}{RESET}")
    print(f"| {title.center(width - 4)} |")
    print(f"{WHITE}{'+' + '-' * (width - 2) + '+'}{RESET}")
    for line in lines:
        print(f"| {line:<{width - 4}} |")
    print(f"{WHITE}{'+' + '-' * (width - 2) + '+'}{RESET}\n")


def get_tiktok_info(
    identifier: str,
    by_id: bool = False,
    download_pic: bool = False,
    timeout: int = 15,
) -> dict:
    identifier = identifier.strip()
    if not by_id and identifier.startswith("@"):
        identifier = identifier[1:]

    url = f"https://www.tiktok.com/@{identifier}"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }

    try:
        response = requests.get(url, headers=headers, timeout=timeout)
    except requests.RequestException as exc:
        return {"error": f"Network request failed: {exc}"}

    if response.status_code != 200:
        return {
            "error": f"Unable to fetch profile. Status code: {response.status_code}"
        }

    html_content = response.text

    try:
        BeautifulSoup(html_content, "lxml")
    except Exception:
        BeautifulSoup(html_content, "html.parser")

    patterns = {
        "user_id": r'"webapp.user-detail":{"userInfo":{"user":{"id":"(\d+)"',
        "unique_id": r'"uniqueId":"(.*?)"',
        "nickname": r'"nickname":"(.*?)"',
        "followers": r'"followerCount":(\d+)',
        "following": r'"followingCount":(\d+)',
        "likes": r'"heartCount":(\d+)',
        "videos": r'"videoCount":(\d+)',
        "signature": r'"signature":"(.*?)"',
        "verified": r'"verified":(true|false)',
        "secUid": r'"secUid":"(.*?)"',
        "commentSetting": r'"commentSetting":(\d+)',
        "privateAccount": r'"privateAccount":(true|false)',
        "region": r'"ttSeller":false,"region":"([^"]*)"',
        "heart": r'"heart":(\d+)',
        "diggCount": r'"diggCount":(\d+)',
        "friendCount": r'"friendCount":(\d+)',
        "profile_pic": r'"avatarLarger":"(.*?)"',
    }

    info = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, html_content)
        info[key] = match.group(1) if match else f"No {key} found"

    if str(info.get("profile_pic", "")).startswith("http"):
        info["profile_pic"] = str(info["profile_pic"]).replace("\\u002F", "/")

    social_links = []
    bio = str(info.get("signature", ""))

    def add_link(entry: str, dedupe_key: str | None = None) -> None:
        check = dedupe_key or entry
        if not any(check in existing for existing in social_links):
            social_links.append(entry)

    # METHOD 1: Extract links with target parameter
    link_urls = re.findall(
        r'href="(https://www\.tiktok\.com/link/v2\?[^"]*?scene=bio_url[^"]*?target=([^"&]+))"',
        html_content,
    )
    for full_url, target in link_urls:
        target_decoded = urllib.parse.unquote(target)
        text_pattern = rf'href="{re.escape(full_url)}"[^>]*>.*?<span[^>]*SpanLink[^>]*>([^<]+)</span>'
        text_match = re.search(text_pattern, html_content, re.DOTALL)
        link_text = text_match.group(1) if text_match else target_decoded
        add_link(f"Link: {link_text} - {target_decoded}", target_decoded)

    # METHOD 2: SpanLink URLs
    for span_text in re.findall(
        r'<span[^>]*class="[^"]*SpanLink[^"]*">([^<]+)</span>', html_content
    ):
        if "." in span_text and " " not in span_text:
            add_link(f"Link: {span_text} - {span_text}", span_text)

    # METHOD 3: target parameters
    for target in re.findall(r'scene=bio_url[^"]*?target=([^"&]+)', html_content):
        target_decoded = urllib.parse.unquote(target)
        text_pattern = (
            rf'target={re.escape(target)}[^>]*>.*?<span[^>]*>([^<]+)</span>'
        )
        text_match = re.search(text_pattern, html_content, re.DOTALL)
        link_text = text_match.group(1) if text_match else target_decoded
        add_link(f"Link: {link_text} - {target_decoded}", target_decoded)

    # METHOD 4: JSON bioLink / shareUrl / DivShareLinks / ABioLink
    for link, _risk in re.findall(
        r'"bioLink":{"link":"([^"]+)","risk":(\d+)}', html_content
    ):
        clean_link = link.replace("\\u002F", "/")
        add_link(f"BioLink: {clean_link}", clean_link)

    for shared_url in re.findall(r'"shareUrl":"([^"]+)"', html_content):
        clean_url = shared_url.replace("\\u002F", "/")
        add_link(f"ShareURL: {clean_url}", clean_url)

    share_div_pattern = re.compile(
        r'<div[^>]*class="[^"]*DivShareLinks[^"]*"[^>]*>(.*?)</div>', re.DOTALL
    )
    for div_match in share_div_pattern.finditer(html_content):
        div_links = re.finditer(
            r'<a[^>]*href="[^"]*scene=bio_url[^"]*target=([^"&]+)"[^>]*>.*?<span[^>]*class="[^"]*SpanLink[^"]*">([^<]+)</span>',
            div_match.group(1),
            re.DOTALL,
        )
        for link_match in div_links:
            target = urllib.parse.unquote(link_match.group(1))
            link_text = link_match.group(2)
            add_link(f"Link: {link_text} - {target}", target)

    for span_text in re.findall(
        r'class="[^"]*ABioLink[^"]*"[^>]*>.*?<span[^>]*class="[^"]*SpanLink[^"]*">([^<]+)</span>',
        html_content,
        re.DOTALL,
    ):
        add_link(f"Link: {span_text} - {span_text}", span_text)

    # METHOD 5: Social handles & email in bio
    social_patterns = {
        "instagram": (r"[iI][gG]:\s*@?([a-zA-Z0-9._]+)", "Instagram: @{u}"),
        "snapchat": (
            r"([sS][cC]|[sS]napchat):\s*@?([a-zA-Z0-9._]+)",
            "Snapchat: {u}",
        ),
        "twitter": (r"([tT]witter|[xX]):\s*@?([a-zA-Z0-9._]+)", "Twitter/X: @{u}"),
        "facebook": (r"[fF][bB]:\s*@?([a-zA-Z0-9._]+)", "Facebook: {u}"),
        "youtube": (r"([yY][tT]|[yY]outube):\s*@?([a-zA-Z0-9._]+)", "YouTube: {u}"),
        "telegram": (r"[tT]elegram:\s*@?([a-zA-Z0-9._]+)", "Telegram: @{u}"),
    }

    for _platform, (pattern, template) in social_patterns.items():
        match = re.search(pattern, bio)
        if match:
            username = (
                match.group(2) if len(match.groups()) > 1 else match.group(1)
            )
            formatted = template.format(u=username)
            add_link(formatted, formatted)

    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", bio)
    if email_match:
        email = email_match.group(0)
        add_link(f"Email: {email}", email)

    info["social_links"] = social_links
    info["profile_url"] = url

    # Output formatting
    print_ascii_art()

    user_info_lines = [
        f"{GREEN}Username:{RESET} {WHITE}{info.get('unique_id', '')}{RESET}",
        f"{GREEN}Nickname:{RESET} {WHITE}{info.get('nickname', '')}{RESET}",
        f"{GREEN}Verified:{RESET} {WHITE}{info.get('verified', 'false')}{RESET}",
        f"{GREEN}Region:{RESET} {WHITE}{info.get('region', '')}{RESET}",
        f"{GREEN}Followers:{RESET} {WHITE}{info.get('followers', '')}{RESET}",
        f"{GREEN}Following:{RESET} {WHITE}{info.get('following', '')}{RESET}",
        f"{GREEN}Likes:{RESET} {WHITE}{info.get('likes', '')}{RESET}",
        f"{GREEN}Videos:{RESET} {WHITE}{info.get('videos', '')}{RESET}",
    ]
    print_box("USER INFORMATION", user_info_lines, width=60)

    bio_lines = [f"{WHITE}{bio.replace(chr(10), ' ')}{RESET}"]
    print_box("BIOGRAPHY", bio_lines, width=60)

    social_lines = (
        [f"{WHITE}{link}{RESET}" for link in social_links]
        if social_links
        else [f"{WHITE}No links found{RESET}"]
    )
    print_box("SOCIAL LINKS", social_lines, width=60)

    url_lines = [f"{GREEN}Profile URL:{RESET} {WHITE}{url}{RESET}"]
    print_box("PROFILE LINK", url_lines, width=65)

    if download_pic and str(info.get("profile_pic", "")).startswith("http"):
        try:
            pic_resp = requests.get(info["profile_pic"], timeout=timeout)
            if pic_resp.status_code == 200:
                safe_name = re.sub(r"[^\w.-]", "_", str(info.get("unique_id", "")))
                filename = f"{safe_name}_profile_pic.jpg"
                with open(filename, "wb") as f:
                    f.write(pic_resp.content)
        except requests.RequestException:
            pass

    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Enhanced TikTok User Information Scraper"
    )
    parser.add_argument("identifier", type=str, help="TikTok username or user ID")
    parser.add_argument(
        "--by_id", action="store_true", help="Treat identifier as user ID"
    )
    parser.add_argument(
        "--download-pic", action="store_true", help="Download profile picture"
    )
    args = parser.parse_args()

    result = get_tiktok_info(
        args.identifier, args.by_id, download_pic=args.download_pic
    )
    if "error" in result:
        print(json.dumps(result, indent=4))
