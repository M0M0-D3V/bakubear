import json
import os
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()
WEBHOOK_URL = os.getenv("BAKUGO_WEBHOOK_URL")
WEBHOOK_HEADER = os.getenv("BAKUGO_WEBHOOK_HEADER")
WEBHOOK_KEY = os.getenv("BAKUGO_WEBHOOK_KEY")
LOG_FILE = "bakubear_log.jsonl"

def log_event(kind, value):
    entry = {"time": datetime.now().isoformat(), "kind": kind, "value": value}
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")

def send_squeeze():
    payload = {"event": "squeeze", "time": datetime.now().isoformat()}
    log_event("squeeze", "pressed")
    if not WEBHOOK_URL:
        print("No BAKUGO_WEBHOOK_URL yet, logged locally only.")
        return
    try:
        r = requests.post(WEBHOOK_URL, json=payload, headers={WEBHOOK_HEADER:WEBHOOK_KEY}, timeout=10)
        print(f"Squeeze sent! Status: {r.status_code}")
    except requests.RequestException as e:
        print(f"Squeeze failed, logged locally: {e}")

print("Press Enter to squeeze Bakubear (Ctrl+C to quit)")
try:
    while True:
        input()
        send_squeeze()
except KeyboardInterrupt:
    print("\nSqueeze tester stopped.")
    