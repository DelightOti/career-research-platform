
import requests
from app.services.source_service import fetch_webpage

urls = [
    "https://example.com",
    "https://www.microsoft.com"
]

for url in urls:
    try:
        content = fetch_webpage(url)
        print(f"\nSUCCESS: {url}")
        print(content[:300])

    except (ValueError, requests.RequestException) as error:
        print(f"\nFAILED: {url}")
        print(f"Reason: {error}")
