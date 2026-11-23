
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=(
        "Research Microsoft's recent AI initiatives. "
        "Summarize three developments and use reliable sources."
    ),
    config=types.GenerateContentConfig(
        tools=[
            types.Tool(
                google_search=types.GoogleSearch()
            )
        ]
    )
)

print("RESEARCH:")
print(response.text)

print("\nSOURCE LINKS:")

if response.candidates:
    metadata = response.candidates[0].grounding_metadata

    if metadata and metadata.grounding_chunks:
        for chunk in metadata.grounding_chunks:
            if chunk.web:
                print(chunk.web.title)
                print(chunk.web.uri)
    else:
        print("No grounding sources returned.")
