
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Load environment variables
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing")

# Create Gemini client
client = genai.Client(api_key=api_key)


def generate_ai_response(prompt: str) -> str:
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned no text")

    return response.text
