"""Check the deployed companion feed against public Blogger posts."""
import json
import re
import sys
from datetime import datetime
from urllib.parse import quote, urlsplit
from urllib.request import urlopen
from zoneinfo import ZoneInfo

SITE = "https://ankitchauhan1794.github.io/fit-aur-tech-hindi"
BLOG = "https://fit-aur-tech-hindi.blogspot.com"


def read_json(url):
    with urlopen(url, timeout=30) as response:
        return json.load(response)


def verify(item, listing):
    label = "fit-tech-" + item["id"]
    matches = [entry for entry in listing["feed"].get("entry", [])
               if entry["title"]["$t"] == item["title"] and any(
                   c.get("term") == label for c in entry.get("category", []))]
    if len(matches) != 1:
        raise ValueError(f"{item['id']}: expected one matching public Blogger post, found {len(matches)}")
    link = next((l["href"] for l in matches[0]["link"] if l["rel"] == "alternate"), "")
    if urlsplit(link).hostname != urlsplit(BLOG).hostname or not link.startswith("https://"):
        raise ValueError("Unexpected public post address")
    return link


def main():
    rows = read_json(SITE + "/blogger-feed.json")
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    if not any(row["date"] == today for row in rows):
        print(f"{today}: no companion article in the deployed feed for this date.")
    # Recheck recent articles so an outage or missed day is still visible.
    for item in sorted(rows, key=lambda row: row["date"], reverse=True)[:7]:
        if not re.fullmatch(r"[a-z0-9-]+", item["id"]):
            raise ValueError("Invalid feed ID")
        label = quote("fit-tech-" + item["id"], safe="")
        listing = read_json(f"{BLOG}/feeds/posts/default/-/{label}?alt=json&max-results=10")
        url = verify(item, listing)
        with urlopen(url, timeout=30) as response:
            if urlsplit(response.geturl()).hostname != urlsplit(BLOG).hostname:
                raise ValueError("Public page redirected off the blog")
        print(item["date"], url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
