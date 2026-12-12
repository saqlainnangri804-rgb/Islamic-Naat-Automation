
import os
import requests

api_key = os.environ["GEMINI_API_KEY"]
model = "gemini-3.8-flash"

prompt = """
Create a completely original Urdu Islamic Naat.

Requirements:
- Write original devotional poetry in Urdu.
- Do not copy existing Naat lyrics.
- Include a suitable title.
- Include a YouTube description.
- Include SEO tags and hashtags.
- Include short thumbnail text.

Return everything in clear Urdu.
"""

url = (
    "https://generativelanguage.googleapis.com/"
    f"v1beta/models/{model}:generateContent"
)

response = requests.post(
    url,
    headers={
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    },
    json={
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    },
    timeout=120
)

response.raise_for_status()
data = response.json()

text = data["candidates"][0]["content"]["parts"][0]["text"]

os.makedirs("output", exist_ok=True)

with open("output/naat_content.txt", "w", encoding="utf-8") as file:
    file.write(text)

print("AI Naat content generated successfully!")
