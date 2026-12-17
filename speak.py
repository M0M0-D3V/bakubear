import asyncio
import subprocess
import sys
import edge_tts

VOICE = "en-US-GuyNeural"
RATE = "+10%"
OUT_FILE = "/tmp/bakubear_tts.mp3"


async def generate_audio(text: str) -> None:
    communicate = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
    await communicate.save(OUT_FILE)


def speak(text: str) -> None:
    asyncio.run(generate_audio(text))
    subprocess.run(["mpg123", "-q", OUT_FILE], check=True)


if __name__ == "__main__":
    line = " ".join(sys.argv[1:]) or "Tch. Quit squeezing me, nerd."
    speak(line)
