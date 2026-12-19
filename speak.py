import asyncio
import subprocess
import sys
import edge_tts

PERSONAS = {
    "bakugo":    {"voice": "en-US-BrianMultilingualNeural", "rate": "-4%", "pitch": "-10Hz"},
    "shikamaru": {"voice": "en-US-SteffanNeural",           "rate": "-2%", "pitch": "+0Hz"},
    "l":         {"voice": "en-US-EricNeural",              "rate": "-2%", "pitch": "+0Hz"},
    "nami":      {"voice": "en-US-AvaNeural",               "rate": "-2%", "pitch": "+4Hz"},
}
OUT_FILE = "/tmp/bakubear_tts.mp3"


async def generate_audio(text: str, persona: str = "bakugo") -> None:
    cfg = PERSONAS.get(persona, PERSONAS["bakugo"])
    communicate = edge_tts.Communicate(
        text,
        voice=cfg["voice"],
        rate=cfg["rate"],
        pitch=cfg["pitch"],
    )
    await communicate.save(OUT_FILE)


def speak(text: str, persona: str = "bakugo") -> None:
    asyncio.run(generate_audio(text, persona))
    subprocess.run(["mpg123", "-q", OUT_FILE], check=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in PERSONAS:
        persona = sys.argv[1]
        line = " ".join(sys.argv[2:]) or "Tch. Quit squeezing me, nerd."
    else:
        persona = "bakugo"
        line = " ".join(sys.argv[1:]) or "Tch. Quit squeezing me, nerd."
    speak(line, persona)
