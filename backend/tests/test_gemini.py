import time
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Find and load backend/.env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Read the secret key from the environment
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Ask Gemini a question
start_time = time.perf_counter()

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Explain what Microsoft does in two sentences."
)

end_time = time.perf_counter()

print(response.text)
print(f"\nResponse time: {end_time - start_time:.2f} seconds")
