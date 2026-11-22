import argparse
import os
import time

import pyttsx3
from Adafruit_IO import Client
from dotenv import load_dotenv

parser = argparse.ArgumentParser(description="Bakubear message listener")
parser.add_argument("--unmuted", action="store_true", help="Allow message output")
args = parser.parse_args()

load_dotenv()

username = os.getenv('ADAFRUIT_IO_USERNAME')
key = os.getenv('ADAFRUIT_IO_KEY')

aio = Client(username, key)

LAST_ID_FILE = "last_id.txt"

def load_last_id():
    try:
        with open(LAST_ID_FILE) as f:
            return f.read().strip() or None
    except FileNotFoundError:
        return None

def save_last_id(msg_id):
    with open(LAST_ID_FILE, "w") as f:
        f.write(str(msg_id))

last_id = load_last_id()
muted = not args.unmuted

def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    engine.stop()

try:
    while True:
        try:
            data = aio.receive('bakubear-messages')
            if data.id != last_id:
                if not muted:
                    print(f"Bakubear says: {data.value}")
                    speak(data.value)
                else:
                    print("[Muted] Message received")
                last_id = data.id
                save_last_id(last_id)
                time.sleep(10)
        except Exception as e:
            print(f"Network hiccup, retrying in 30s: {e}")
            time.sleep(30)
except KeyboardInterrupt:
    print("\nBakubear listener stopped.")