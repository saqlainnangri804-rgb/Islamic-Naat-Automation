
import os
import subprocess

os.makedirs("output", exist_ok=True)

# Background image required
image = "background.jpg"

# Audio file required
audio = "naat.mp3"

if not os.path.exists(image):
    raise FileNotFoundError("background.jpg is missing")

if not os.path.exists(audio):
    raise FileNotFoundError("naat.mp3 is missing")

subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1",
    "-i", image,
    "-i", audio,
    "-c:v", "libx264",
    "-tune", "stillimage",
    "-c:a", "aac",
    "-b:a", "192k",
    "-pix_fmt", "yuv420p",
    "-shortest",
    "output/naat_video.mp4"
], check=True)

print("Video created successfully!")
