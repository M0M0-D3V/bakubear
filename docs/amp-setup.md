# MAX98357A Amp Setup (Dec 14, 2026)

## Wiring (amp → Pi Zero W physical pin)
| Amp pin | Pi pin | What it does |
|---------|--------|--------------|
| Vin     | 2      | 5V power     |
| GND     | 6      | ground       |
| BCLK    | 12     | bit clock    |
| LRC     | 35     | left/right clock (picks which speaker channel) |
| DIN     | 40     | audio data   |

GAIN and SD: left open (not connected)

## Speaker
- 4Ω 3W, plug snipped, wires in screw terminal: red → +, black → −

## config.txt changes (/boot/firmware/config.txt)
- Commented out: `# dtparam=audio=on`
- Added under [all]: `dtoverlay=max98357a`

## Tests
- `aplay -l` shows: card 0 MAX98357A
- `speaker-test -c2 -t wav -l 1`: worked, first sound 🎉
- Temp idle 35.8°C, after playback 39.5°C → PETG needed? No (well under ~50°C)

## Open issues
- Pi reboots / no SSH after power swaps → next: check the SD card in the laptop, or plug in a monitor
- Need female-to-female jumpers for inside the bear