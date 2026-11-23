
from app.services.ai_service import generate_ai_response
from app.services.source_service import fetch_company_sources


def generate_company_research(company_name: str, topic: str) -> dict:
    sources = fetch_company_sources(company_name)

    if not sources:
        return {
            "content": "No accessible research sources found for this company.",
            "sources": []
        }

    source_text = ""

    for source in sources:
        source_text += f"""
        Source URL: {source['url']}
        Source Content: {source['content']}
        """

    prompt = f"""
    You are a career research assistant.

    Company: {company_name}
    Research Topic: {topic}

    Use ONLY the information from the sources below.

    {source_text}

    Write a research report covering:
    1. Company overview
    2. Relevant initiatives related to the topic
    3. Technologies mentioned in the sources
    4. Why this matters for students preparing for career fairs

    If information is missing, say so.
    Do not invent facts.
    Include source URLs for factual claims.
    """

    report = generate_ai_response(prompt)

    return {
        "content": report,
        "sources": [source["url"] for source in sources]
}
