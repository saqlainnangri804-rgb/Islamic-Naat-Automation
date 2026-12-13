
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

OUTPUT = "output"
AUDIO = os.path.join(OUTPUT, "naat.mp3")
VIDEO = os.path.join(OUTPUT, "naat_video.mp4")
THUMBNAIL = os.path.join(OUTPUT, "thumbnail.jpg")

os.makedirs(OUTPUT, exist_ok=True)

def make_thumbnail(title):
    image = Image.new("RGB", (1280, 720), "#10182b")
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (55, 55, 1225, 665),
        radius=35,
        outline="#d8b56d",
        width=5
    )

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    title_font = ImageFont.truetype(font_path, 66)
    subtitle_font = ImageFont.truetype(font_path, 34)

    draw.text(
        (640, 285),
        title,
        fill="#f4d58d",
        font=title_font,
        anchor="mm"
    )

    draw.text(
        (640, 390),
        "ISLAMIC NAAT",
        fill="white",
        font=subtitle_font,
        anchor="mm"
    )

    image.save(THUMBNAIL, quality=95)
    print("Thumbnail created:", THUMBNAIL)

def make_video():
    if not os.path.exists(AUDIO):
        raise FileNotFoundError(
            "Audio missing: " + AUDIO
        )

    title = "Beautiful Urdu Naat"
    make_thumbnail(title)

    command = [
        "ffmpeg", "-y",
        "-i", AUDIO,
        "-filter_complex",
        (
            "color=c=#10182b:s=1920x1080:r=30[bg];"
            "[0:a]showwaves=s=1500x260:mode=cline:"
            "colors=0xd8b56d:rate=30[wave];"
            "[bg][wave]overlay=(W-w)/2:650,"
            "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            "text='Beautiful Urdu Naat':"
            "fontcolor=0xf4d58d:fontsize=72:"
            "x=(w-text_w)/2:y=350"
        ),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        VIDEO
    ]

    subprocess.run(command, check=True)
    print("Video created:", VIDEO)

if __name__ == "__main__":
    make_video()
