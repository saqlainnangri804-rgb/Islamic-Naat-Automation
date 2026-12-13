
import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY secret is missing.")

client = genai.Client(api_key=api_key)

prompt = """
Create a completely original Urdu Islamic Naat.

Requirements:
- Write original devotional poetry.
- Do not copy existing Naat lyrics.
- Include a suitable Urdu title.
- Include the complete Naat.
- Include a YouTube description.
- Include SEO tags and hashtags.
- Include short thumbnail text.

Return everything in clear Urdu with separate headings.
"""

print("Generating original Naat content...")

try:
    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        store=False
    )

    generated_text = response.output_text

    if not generated_text:
        raise RuntimeError("Gemini returned empty content.")

    os.makedirs("output", exist_ok=True)

    with open("output/naat_content.txt", "w", encoding="utf-8") as file:
        file.write(generated_text)

    print("SUCCESS: Original Naat content generated!")

except Exception as error:
    print("GENERATION ERROR:", repr(error))
    raise
