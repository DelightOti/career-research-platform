from app.services.source_registry import get_company_sources
import requests
from bs4 import BeautifulSoup


def fetch_webpage(url: str) -> str:
    response = requests.get(
        url,
        timeout=10,
        headers={"User-Agent": "CareerResearchPlatform/0.1"}
    )

    response.raise_for_status()
    if "Your request has been blocked" in response.text:
        raise ValueError("Website blocked automated access")

    soup = BeautifulSoup(response.text, "html.parser")

    for element in soup(["script", "style", "nav", "footer"]):
        element.decompose()

    text = soup.get_text(separator=" ", strip=True)

    return text[:5000]


def fetch_company_sources(company_name: str) -> list[dict]:
    urls = get_company_sources(company_name)
    results = []

    for url in urls:
        try:
            content = fetch_webpage(url)

            results.append({
                "url": url,
                "content": content
            })

        except (requests.RequestException, ValueError) as error:
            print(f"Could not retrieve {url}: {error}")

    return results
