
from unittest.mock import patch
from app.services.research_service import generate_company_research


fake_sources = [
    {
        "url": "https://research.ibm.com/",
        "content": "IBM Research develops artificial intelligence technologies."
    }
]


with patch(
    "app.services.research_service.fetch_company_sources",
    return_value=fake_sources
):
    with patch(
        "app.services.research_service.generate_ai_response",
        return_value="Mock IBM research report."
    ) as mock_ai:

        result = generate_company_research(
            company_name="IBM",
            topic="Artificial Intelligence"
        )

        prompt = mock_ai.call_args.args[0]

        assert "IBM" in prompt
        assert "Artificial Intelligence" in prompt
        assert "https://research.ibm.com/" in prompt
        assert "IBM Research develops artificial intelligence technologies." in prompt

        assert result["content"] == "Mock IBM research report."
        assert result["sources"] == ["https://research.ibm.com/"]

        print("PASS: Research content and source URLs returned correctly!")
        print("RESULT:", result)


# Test what happens when no sources are available
with patch(
    "app.services.research_service.fetch_company_sources",
    return_value=[]
):
    with patch(
        "app.services.research_service.generate_ai_response"
    ) as mock_ai:

        result = generate_company_research(
            company_name="Unknown Company",
            topic="Artificial Intelligence"
        )

        assert result["content"] == "No accessible research sources found for this company."
        assert result["sources"] == []

        mock_ai.assert_not_called()

        print("PASS: Missing sources handled correctly!")
