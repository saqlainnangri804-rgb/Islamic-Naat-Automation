
import os
import requests

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from GitHub Secrets")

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

url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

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

if response.status_code != 200:
    print("Gemini API Error:", response.status_code)
    print(response.text[:2000])
    raise RuntimeError("Gemini content generation failed")

data = response.json()

try:
    generated_text = data["candidates"][0]["content"]["parts"][0]["text"]
except (KeyError, IndexError, TypeError):
    print("Unexpected API response:", data)
    raise RuntimeError("Could not read Gemini response")

os.makedirs("output", exist_ok=True)

with open("output/naat_content.txt", "w", encoding="utf-8") as file:
    file.write(generated_text)

print("AI Naat content generated successfully!")
