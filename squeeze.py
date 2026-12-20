import json
import os
from datetime import datetime, timezone
import requests
from dotenv import load_dotenv
from gpiozero import Button

load_dotenv()
WEBHOOK_URL = os.getenv("BAKUGO_WEBHOOK_URL")
WEBHOOK_HEADER = os.getenv("BAKUGO_WEBHOOK_HEADER")
WEBHOOK_KEY = os.getenv("BAKUGO_WEBHOOK_KEY")
LOG_FILE = "bakubear_log.jsonl"

def next_id():
    if not os.path.exists(LOG_FILE):
        return 1
    with open(LOG_FILE) as f:
        return sum(1 for line in f if line.strip()) + 1

def log_event(event_type):
    entry = {
        "id": next_id(),
        "type": "squeeze",
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")

def send_squeeze():
    payload = {"event": "squeeze", "time": datetime.now().isoformat()}
    log_event("squeeze")
    if not WEBHOOK_URL:
        print("No BAKUGO_WEBHOOK_URL yet, logged locally only.")
        return
    try:
        r = requests.post(WEBHOOK_URL, json=payload, headers={WEBHOOK_HEADER:WEBHOOK_KEY}, timeout=10)
        print(f"Squeeze sent! Status: {r.status_code}")
    except requests.RequestException as e:
        print(f"Squeeze failed, logged locally: {e}")

button = Button(27, pull_up=True, bounce_time=0.2)

print("Press the squeeze button (Ctrl+C to quit)")
try:
    while True:
        button.wait_for_press()
        send_squeeze()
        button.wait_for_release()
except KeyboardInterrupt:
    print("\nSqueeze tester stopped.")
    
