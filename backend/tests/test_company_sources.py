
from unittest.mock import patch
from app.services.source_service import fetch_company_sources

with patch(
    "app.services.source_service.fetch_webpage",
    return_value="IBM Research develops AI technologies."
):
    results = fetch_company_sources("IBM")

    assert len(results) == 1
    assert results[0]["url"] == "https://research.ibm.com/"
    assert "AI technologies" in results[0]["content"]

    print("PASS: Company sources retrieved successfully!")
    print(results)