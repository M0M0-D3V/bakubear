"""Senku relay: Notion page -> Adafruit IO senku-messages feed.

Claude (Senku) writes lines on one Notion page. This script checks that page
every POLL_SECONDS and sends each new line to the bear-messages.senku-messages
feed, which listen_mqtt.py already speaks in the Senku voice.

The Adafruit IO key never leaves the Pi: it is read from .env like the other
scripts. Nothing is opened to the internet; the Pi only makes outgoing calls.

.env needs (in addition to ADAFRUIT_IO_USERNAME / ADAFRUIT_IO_KEY):
    NOTION_TOKEN=...            # internal integration secret
    SENKU_NOTION_PAGE_ID=...    # the page id, or the whole page link
Optional:
    SENKU_FEED=bear-messages.senku-messages
    SENKU_POLL_SECONDS=60
"""
import argparse
import json
import os
import re
import time

import requests
from Adafruit_IO import Client
from dotenv import load_dotenv

NOTION_VERSION = "2022-06-28"
SEEN_FILE = "senku_seen.json"
MAX_PER_POLL = 5        # Adafruit IO free tier allows 30 data points a minute
SEND_GAP_SECONDS = 2
TEXT_BLOCKS = {
    "paragraph", "to_do", "bulleted_list_item", "numbered_list_item",
    "quote", "callout", "heading_1", "heading_2", "heading_3",
}


def page_id_from(value: str) -> str:
    """Accept a bare id, a dashed id, or a full Notion link."""
    hex_only = re.sub(r"[^0-9a-fA-F]", "", value.split("?")[0])
    if len(hex_only) < 32:
        raise SystemExit("SENKU_NOTION_PAGE_ID doesn't look like a Notion page id.")
    return hex_only[-32:]


def load_seen():
    try:
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    except FileNotFoundError:
        return None


def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(sorted(seen), f)


def fetch_lines(token: str, page_id: str):
    """Return [(block_id, text), ...] for the page's text blocks, in page order."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": NOTION_VERSION,
    }
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    params = {"page_size": 100}
    lines = []
    while True:
        r = requests.get(url, headers=headers, params=params, timeout=15)
        r.raise_for_status()
        body = r.json()
        for block in body.get("results", []):
            kind = block.get("type")
            if kind not in TEXT_BLOCKS:
                continue
            rich = block.get(kind, {}).get("rich_text", [])
            text = "".join(part.get("plain_text", "") for part in rich).strip()
            if text:
                lines.append((block["id"], text))
        if not body.get("has_more"):
            return lines
        params["start_cursor"] = body["next_cursor"]


def poll_once(aio, feed, token, page_id, seen):
    lines = fetch_lines(token, page_id)
    new = [(bid, text) for bid, text in lines if bid not in seen]
    for bid, text in new[:MAX_PER_POLL]:
        aio.send_data(feed, text)
        print(f"[senku] sent: {text}")
        seen.add(bid)
        save_seen(seen)
        time.sleep(SEND_GAP_SECONDS)
    if len(new) > MAX_PER_POLL:
        print(f"[senku] {len(new) - MAX_PER_POLL} more waiting for the next check")


def main():
    parser = argparse.ArgumentParser(description="Relay Senku's Notion lines to the bear")
    parser.add_argument("--once", action="store_true", help="Check one time and exit")
    parser.add_argument("--send-existing", action="store_true",
                        help="On first run, also send lines already on the page")
    args = parser.parse_args()

    load_dotenv()
    username = os.getenv("ADAFRUIT_IO_USERNAME")
    key = os.getenv("ADAFRUIT_IO_KEY")
    token = os.getenv("NOTION_TOKEN")
    page_value = os.getenv("SENKU_NOTION_PAGE_ID")
    feed = os.getenv("SENKU_FEED", "bear-messages.senku-messages")
    poll_seconds = int(os.getenv("SENKU_POLL_SECONDS", "60"))

    missing = [name for name, val in [
        ("ADAFRUIT_IO_USERNAME", username), ("ADAFRUIT_IO_KEY", key),
        ("NOTION_TOKEN", token), ("SENKU_NOTION_PAGE_ID", page_value),
    ] if not val]
    if missing:
        raise SystemExit(f"Missing in .env: {', '.join(missing)}")

    page_id = page_id_from(page_value)
    aio = Client(username, key)

    seen = load_seen()
    if seen is None:
        seen = set()
        if not args.send_existing:
            # First run: don't read out everything already on the page.
            seen = {bid for bid, _ in fetch_lines(token, page_id)}
            save_seen(seen)
            print(f"[senku] first run, skipped {len(seen)} existing line(s)")

    print(f"[senku] watching Notion page for {feed} every {poll_seconds}s")
    while True:
        try:
            poll_once(aio, feed, token, page_id, seen)
        except requests.RequestException as e:
            print(f"[senku] Notion check failed: {e}")
        except Exception as e:
            print(f"[senku] send failed: {e}")
        if args.once:
            break
        time.sleep(poll_seconds)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSenku relay stopped.")
