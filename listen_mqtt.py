import argparse
import os
import socket
import threading
import time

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

announced = False
FEED_TO_PERSONA = {
    "bakubear-messages":                "bakugo",
    "bear-messages.bakubear-messages":  "bakugo",
    "bear-messages.shikamaru-messages": "shikamaru",
    "bear-messages.nami-messages":      "nami",
    "bear-messages.beru-messages":      "l",
    "bear-messages.marin-messages":     "marin",
    "bear-messages.bisky-messages":     "bisky",
    "bear-messages.izuku-messages":     "izuku",
    "bear-messages.jinshi-messages":    "jinshi",
    "bear-messages.senku-messages":     "senku",
}
LOW_BATTERY_PCT = 20
RESET_BATTERY_PCT = 25
CHECK_INTERVAL_SEC = 300

def query_pisugar(cmd: str) -> str:
    with socket.create_connection(("127.0.0.1", 8423), timeout=3) as s:
        s.sendall(f"{cmd}\n".encode())
        data = s.recv(1024).decode().strip()
    # pisugar replies like "battery: 78.5" -> grab the value after ": "
    return data.split(": ", 1)[1]

def battery_watch():
    warned = False
    while True:
        try:
            pct = float(query_pisugar("get battery"))
            plugged = query_pisugar("get battery_power_plugged").lower() == "true"

            if pct < LOW_BATTERY_PCT and not plugged and not warned:
                warned = True
                if not muted:
                    speak(f"Oi, Kazuki! I'm down to {int(round(pct))}% battery! Plug me in before I die, dork!", "bakugo",)
            elif plugged or pct >= RESET_BATTERY_PCT:
                warned = False
        except Exception as e:
            print(f"Battery check error: {e}")

        time.sleep(CHECK_INTERVAL_SEC)

def connected(client):
    global announced
    print("Connected! Listening for Bakubear messages...")
    for feed in FEED_TO_PERSONA:
        client.subscribe(feed)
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
        persona = FEED_TO_PERSONA.get(feed_id, "bakugo")
        print(f"[{persona}] says: {payload}")
        try:
            speak(payload, persona)
        except Exception as e:
            print(f"TTS error: {e}")

client = MQTTClient(username, key)
client.on_connect = connected
client.on_disconnect = disconnected
client.on_message = message
threading.Thread(target=battery_watch, daemon=True).start()
client.connect()
try:
    client.loop_blocking()
except KeyboardInterrupt:
    print("\nBakubear listener stopped.")
