"""Regression test: POST /companies/{id}/research must persist content and sources.

Runs fully offline: an in-memory SQLite database stands in for PostgreSQL,
and the website fetch and Gemini call are mocked.

Run from the backend folder:  python -m tests.test_research_endpoint
"""

import json
import os
from unittest.mock import patch

# ai_service requires a key at import time; a placeholder is enough because
# Gemini is never called in this test. A real key in backend/.env still wins.
os.environ.setdefault("GEMINI_API_KEY", "test-placeholder-not-a-real-key")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main
from app.models import Base, CompanyResearch

FAKE_SOURCES = [
    {
        "url": "https://research.ibm.com/",
        "content": "IBM Research develops artificial intelligence technologies.",
    }
]
FAKE_REPORT = "Mock Gemini report about IBM and AI."


def test_create_research_persists_content_and_sources():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    with patch.object(main, "SessionLocal", TestSession), patch(
        "app.services.research_service.fetch_company_sources",
        return_value=FAKE_SOURCES,
    ), patch(
        "app.services.research_service.generate_ai_response",
        return_value=FAKE_REPORT,
    ) as mock_gemini:
        client = TestClient(main.app)

        created = client.post("/companies", json={"name": "IBM"})
        assert created.status_code == 200, created.text
        company_id = created.json()["id"]

        response = client.post(
            f"/companies/{company_id}/research",
            json={"topic": "Artificial Intelligence"},
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["content"] == FAKE_REPORT
        assert body["sources"] == ["https://research.ibm.com/"]
        mock_gemini.assert_called_once()

        # Check what was actually written to the database.
        with TestSession() as db:
            row = db.query(CompanyResearch).one()
            assert row.company_id == company_id
            assert row.topic == "Artificial Intelligence"
            assert row.content == FAKE_REPORT
            assert json.loads(row.sources) == ["https://research.ibm.com/"]

        # The saved report is returned by the read endpoint.
        listed = client.get(f"/companies/{company_id}/research")
        assert listed.status_code == 200, listed.text
        reports = listed.json()
        assert len(reports) == 1
        assert reports[0]["content"] == FAKE_REPORT
        assert json.loads(reports[0]["sources"]) == ["https://research.ibm.com/"]


if __name__ == "__main__":
    test_create_research_persists_content_and_sources()
    print("PASS: Research endpoint persists content and sources!")
