
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

OUTPUT = Path("output")
LYRICS_FILE = OUTPUT / "naat_content.txt"
AUDIO_FILE = OUTPUT / "naat.mp3"
THUMBNAIL = OUTPUT / "thumbnail.jpg"
VIDEO = OUTPUT / "naat_video.mp4"

VOICE = "ur-PK-UzmaNeural"


def create_thumbnail():
    image = Image.new("RGB", (1280, 720))
    pixels = image.load()

    for y in range(720):
        for x in range(1280):
            pixels[x, y] = (
                12,
                25 + int(y / 30),
                65 + int(x / 35)
            )

    draw = ImageDraw.Draw(image)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    font = ImageFont.truetype(font_path, 68)
    small = ImageFont.truetype(font_path,  thirty := 30)

    draw.text((100, 260), "ISLAMIC NAAT", font=font, fill="white")
    draw.text((105, 370), "Original Urdu Naat", font=small, fill="white")
    draw.text((105, 430), "Devotional Voice Test", font=small, fill="#ddddff")

    image.save(THUMBNAIL, quality=95)


async def generate_audio(text):
    communicator = edge_tts.Communicate(
        text=text,
        voice=VOICE,
        rate="-10%",
        pitch="+0Hz"
    )
    await communicator.save(str(AUDIO_FILE))


def main():
    OUTPUT.mkdir(exist_ok=True)

    if not LYRICS_FILE.exists():
        raise FileNotFoundError(
            "output/naat_content.txt missing. Check generate_content.py"
        )

    lyrics = LYRICS_FILE.read_text(encoding="utf-8").strip()

    if len(lyrics) < 20:
        raise ValueError("Naat content is empty or too short.")

    print("Generating Urdu female voice...")
    asyncio.run(generate_audio(lyrics))

    if not AUDIO_FILE.exists() or AUDIO_FILE.stat().st_size == 0:
        raise RuntimeError("Audio generation failed.")

    print("Creating thumbnail...")
    create_thumbnail()

    print("Creating MP4 video...")
    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-framerate", "1",
        "-i", str(THUMBNAIL),
        "-i", str(AUDIO_FILE),
        "-vf",
        "scale=1280:720:force_original_aspect_ratio=increase,"
        "crop=1280:720,format=yuv420p",
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(VIDEO)
    ], check=True)

    metadata = {
        "title": "Original Urdu Naat | Islamic Naat Automation Test",
        "description": (
            "An original Urdu Naat generated through an automated workflow. "
            "Female Urdu text-to-speech voice test. "
            "#Naat #UrduNaat #Islamic"
        ),
        "tags": [
            "Urdu Naat",
            "Islamic Naat",
            "Original Naat",
            "Urdu Islamic"
        ]
    }

    (OUTPUT / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("SUCCESS: Audio, thumbnail, video and metadata created.")


if __name__ == "__main__":
    main()
