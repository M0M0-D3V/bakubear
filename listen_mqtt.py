import argparse
import os

from speak import speak
from Adafruit_IO import MQTTClient
from dotenv import load_dotenv

parser = argparse.ArgumentParser(description="Bakubear MQTT listener")
parser.add_argument("--unmuted", action="store_true", help="Allow message output")
args = parser.parse_args()
muted = not args.unmuted

load_dotenv()
username = os.getenv("ADAFRUIT_IO_USERNAME")
key = os.getenv("ADAFRUIT_IO_KEY")

FEEDGROUP = "bear-messages.bakubear-messages"
FEED = "bakubear-messages"
announced = False

def connected(client):
    global announced
    print("Connected! Listening for Bakubear messages...")
    client.subscribe(FEED)
    client.subscribe(FEEDGROUP)
    if not muted and not announced:
        announced = True
        try:
            speak("Bakubear is awake and online.")
        except Exception as e:
            print (f"TTS error: {e}")

def disconnected(client):
    print("Disconnected from Adafruit IO.")

def message(client, feed_id, payload):
    if muted:
        print("[Muted] Message received")
    else:
        print(f"Bakubear says: {payload}")
        try:
            speak(payload)
        except Exception as e:
            print(f"TTS error: {e}")

client = MQTTClient(username, key)
client.on_connect = connected
client.on_disconnect = disconnected
client.on_message = message

client.connect()
try:
    client.loop_blocking()
except KeyboardInterrupt:
    print("\nBakubear listener stopped.")
