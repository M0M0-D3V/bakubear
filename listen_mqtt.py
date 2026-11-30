import argparse
import os

import pyttsx3
from Adafruit_IO import MQTTClient
from dotenv import load_dotenv

parser = argparse.ArgumentParser(description="Bakubear MQTT listener")
parser.add_argument("--unmuted", action="store_true", help="Allow message output")
args = parser.parse_args()
muted = not args.unmuted

load_dotenv()
username = os.getenv("ADAFRUIT_IO_USERNAME")
key = os.getenv("ADAFRUIT_IO_KEY")

FEED = "bakubear-messages"

def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    engine.stop()

def connected(client):
    print("Connected! Listening for Bakubear messages...")
    client.subscribe(FEED)

def disconnected(client):
    print("Disconnected from Adafruit IO.")

def message(client, feed_id, payload):
    if muted:
        print("[Muted] Message received")
    else:
        print(f"Bakubear says: {payload}")
        speak(payload)

client = MQTTClient(username, key)
client.on_connect = connected
client.on_disconnect = disconnected
client.on_message = message

client.connect()
try:
    client.loop_blocking()
except KeyboardInterrupt:
    print("\nBakubear listener stopped.")