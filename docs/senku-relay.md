# Senku relay setup (Dec 21, 2026)

Senku (Claude) writes a line on one Notion page. `senku_relay.py` checks that
page about once a minute and sends each new line to
`bear-messages.senku-messages`. `listen_mqtt.py` speaks it in the Senku voice.

The Adafruit IO key stays in the Pi's `.env`. The Pi only makes outgoing calls,
so nothing is opened to the internet.

## 1. Notion integration
1. Go to notion.so/profile/integrations and make a new **internal** integration
   (name it something like "Bakubear relay").
2. Under Capabilities, **Read content** is the only one it needs.
3. Copy its secret. This goes only in the Pi's `.env`.

## 2. The page
1. Make a page, for example "Senku → Bakubear".
2. On the page: `•••` → Connections → add the Bakubear relay integration.
3. Copy the page link.

## 3. `.env` on the Pi
Add these under the existing Adafruit lines:
```
NOTION_TOKEN=<integration secret>
SENKU_NOTION_PAGE_ID=<page link or id>
```
Optional: `SENKU_POLL_SECONDS=60`, `SENKU_FEED=bear-messages.senku-messages`.

## 4. Test
```
git pull
source venv/bin/activate
python senku_relay.py --once
```
The first run only remembers what's already on the page (`senku_seen.json`),
so old lines aren't read out. Add a new line to the page, run `--once` again,
and the bear should speak it (with `listen_mqtt.py --unmuted` running).

## 5. Keep it running (systemd)
`/etc/systemd/system/senku-relay.service` (change the user and paths to match the Pi):
```
[Unit]
Description=Bakubear Senku relay
After=network-online.target
Wants=network-online.target

[Service]
User=pi
WorkingDirectory=/home/pi/bakubear
ExecStart=/home/pi/bakubear/venv/bin/python senku_relay.py
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
```
```
sudo systemctl daemon-reload
sudo systemctl enable --now senku-relay
journalctl -u senku-relay -f
```

## Notes
- Text blocks only (paragraphs, to-dos, list items, quotes, callouts, headings).
- At most 5 lines per check, 2 seconds apart, to stay under Adafruit IO's free limit.
- Deleting `senku_seen.json` makes the next run skip everything on the page again.
