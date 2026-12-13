


import os
from google import genai

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY secret is missing.")

client = genai.Client(api_key=api_key)

prompt = """
Write a completely original Urdu Islamic Naat.

Requirements:
- Use respectful devotional language.
- Do not copy existing Naat lyrics.
- Create a suitable Urdu title.
- Write the complete original Naat.
- Add a YouTube description.
- Add relevant SEO tags and hashtags.
- Add short thumbnail text.

Return the result in clear Urdu with separate headings.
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
