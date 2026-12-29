import asyncio
import subprocess
import sys
import edge_tts

PERSONAS = {
    "bakugo":    {"voice": "en-US-BrianMultilingualNeural",   "rate": "-4%", "pitch": "-10Hz"},
    "shikamaru": {"voice": "en-US-SteffanNeural",             "rate": "-2%", "pitch": "+0Hz"},
    "l":         {"voice": "en-US-EricNeural",                "rate": "-2%", "pitch": "+0Hz"},
    "nami":      {"voice": "en-US-AvaNeural",                 "rate": "-2%", "pitch": "+4Hz"},
    "marin":     {"voice": "en-US-EmmaNeural",                "rate": "+4%", "pitch": "+6Hz"},
    "bisky":     {"voice": "en-US-AnaNeural",                 "rate": "+2%", "pitch": "-10Hz"},
    "izuku":     {"voice": "en-US-AndrewMultilingualNeural",  "rate": "+2%", "pitch": "+2Hz"},
    "jinshi":    {"voice": "ko-KR-HyunsuMultilingualNeural", "rate": "-2%", "pitch": "-12Hz"},
    "senku":     {"voice": "en-CA-LiamNeural",                "rate": "+6%", "pitch": "+2Hz"},
}

async def generate_audio(text: str, persona: str = "bakugo") -> None:
    cfg = PERSONAS.get(persona, PERSONAS["bakugo"])
    communicate = edge_tts.Communicate(
        text,
        voice=cfg["voice"],
        rate=cfg["rate"],
        pitch=cfg["pitch"],
    )

    player = subprocess.Popen(
        ["mpg123", "-q", "-f", "16000", "-"],
        stdin=subprocess.PIPE,
    )

    try:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                player.stdin.write(chunk["data"])
                player.stdin.flush()
    finally:
        player.stdin.close()
        player.wait()

    if player.returncode != 0:
        raise subprocess.CalledProcessError(player.returncode, "mpg123")


def speak(text: str, persona: str = "bakugo") -> None:
    asyncio.run(generate_audio(text, persona))

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in PERSONAS:
        persona = sys.argv[1]
        line = " ".join(sys.argv[2:]) or "Tch. Quit squeezing me, nerd."
    else:
        persona = "bakugo"
        line = " ".join(sys.argv[1:]) or "Tch. Quit squeezing me, nerd."
    speak(line, persona)
