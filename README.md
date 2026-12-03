# Career Research Platform

A backend API that helps college students research companies before career fairs and recruiter conversations. You save a company, choose a research topic, and the API pulls text from the company's own public research pages and uses Google Gemini to write a short report grounded in those pages, with the source URLs attached.

> **Status: early-stage backend prototype.** The REST API, database layer and source-grounded research pipeline work. There is no frontend yet, and the source list currently covers three companies. See [Current limitations](#current-limitations) and [Planned features](#planned-features).

## Technology stack

| Area | Technology |
|------|------------|
| Language | Python 3.11 |
| Web API | FastAPI, Uvicorn |
| Database | PostgreSQL, SQLAlchemy 2.x ORM, psycopg 3 |
| Migrations | Alembic |
| AI | Google Gemini via the `google-genai` SDK |
| Web retrieval | requests, Beautiful Soup 4 |
| Configuration | python-dotenv (`backend/.env`) |

## Implemented features

- **Company management**
  - `POST /companies`: save a company (name, optional industry and website). Duplicate names are rejected with `409 Conflict`.
  - `GET /companies`: list all companies.
  - `GET /companies/{company_id}`: get one company (`404` if missing).
- **Source-grounded research reports**
  - `POST /companies/{company_id}/research` with `{"topic": "..."}`:
    1. Looks up the company's approved source URLs in a built-in registry.
    2. Downloads each page, strips scripts, styles, navigation and footers, and keeps the first 5,000 characters of text.
    3. Sends that text to Gemini with instructions to use only the supplied sources, say when information is missing, and cite source URLs.
    4. Saves the report and its source URLs to PostgreSQL and returns them.
  - If no source can be retrieved, the API returns a "no accessible research sources" message and does not call Gemini.
  - `GET /companies/{company_id}/research`: list saved reports for a company.
- **Database schema managed by Alembic**: `companies` and `company_research` tables, a unique constraint on company names, and a `sources` column.
- **Health check**: `GET /` returns a running message.

## Current limitations

- **Source coverage**: the source registry ([`source_registry.py`](backend/app/services/source_registry.py)) covers only Microsoft, IBM and Google. Any other company gets the "no accessible research sources" response.
- **Live web content**: pages are fetched at request time. A site that blocks automated requests, or changes its layout, gives fewer or no sources.
- **Gemini availability**: research generation depends on the Gemini API, which can return `503 UNAVAILABLE` at times of high demand. The error is not yet retried or turned into a friendly API response.
- **Sources format**: `GET /companies/{company_id}/research` returns `sources` as a JSON-encoded string (for example `"[\"https://research.ibm.com/\"]"`), the way it is stored. `POST` returns it as a list.
- **No authentication, rate limiting or frontend.** The API is intended to run locally.
- **Tests are runnable scripts**, not a pytest suite (see [Testing](#testing)).

## Planned features

These are not built yet:

- Recruiter-conversation preparation (suggested questions and talking points based on a report)
- A larger, maintainable source registry covering more companies
- Retry and clear error responses when Gemini is unavailable
- A pytest test suite with fixtures, and continuous integration
- A web frontend

## Project structure

```
backend/
├── app/
│   ├── main.py               # FastAPI app and endpoints
│   ├── database.py           # SQLAlchemy engine and session (reads backend/.env)
│   ├── models.py             # Company and CompanyResearch tables
│   ├── schemas.py            # Pydantic request/response models
│   └── services/
│       ├── source_registry.py  # Approved source URLs per company
│       ├── source_service.py   # Fetches and cleans source pages
│       ├── ai_service.py       # Gemini client
│       └── research_service.py # Builds the grounded prompt and report
├── alembic/                  # Database migrations
├── tests/                    # Runnable test scripts (see Testing)
├── requirements.txt
└── .env.example              # Template for backend/.env
```

## Setup

**Prerequisites:** Python 3.11+, a running PostgreSQL server, and a [Google Gemini API key](https://aistudio.google.com/apikey).

All commands run from the `backend` folder.

1. **Create and activate a virtual environment**

   ```bash
   cd backend
   python -m venv .venv
   # Windows (PowerShell):  .venv\Scripts\Activate.ps1
   # macOS/Linux:           source .venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Copy the template and fill in your own values:

   ```bash
   cp .env.example .env      # Windows PowerShell: Copy-Item .env.example .env
   ```

   | Variable | Purpose |
   |----------|---------|
   | `DB_USER`, `DB_PASSWORD` | PostgreSQL login |
   | `DB_HOST`, `DB_PORT` | PostgreSQL server (default port 5432) |
   | `DB_NAME` | Database name |
   | `GEMINI_API_KEY` | Google Gemini API key |

   `backend/.env` is git-ignored. Do not commit it.

4. **Create the database and run migrations**

   Create an empty database with the name you set in `DB_NAME`, then:

   ```bash
   alembic upgrade head
   ```

5. **Start the API**

   ```bash
   uvicorn app.main:app --reload
   ```

   Interactive API docs are then at http://127.0.0.1:8000/docs.

### Example

```bash
curl -X POST http://127.0.0.1:8000/companies \
     -H "Content-Type: application/json" \
     -d '{"name": "IBM", "industry": "Technology", "website": "https://www.ibm.com"}'

curl -X POST http://127.0.0.1:8000/companies/1/research \
     -H "Content-Type: application/json" \
     -d '{"topic": "Artificial Intelligence"}'
```

## Testing

The tests are standalone scripts. Run each one from the `backend` folder with `python -m tests.<name>`. A script exits with an error if a check fails.

**Offline tests.** No network or database needed. External calls are mocked.

| Command | What it checks |
|---------|----------------|
| `python -m tests.test_research_endpoint` | The research endpoint saves the report content and source URLs, and the read endpoint returns them. Uses an in-memory SQLite database and a mocked Gemini response. |
| `python -m tests.test_research_mock` | The prompt contains the company, topic, source URLs and source text, and Gemini is skipped when there are no sources. Needs `GEMINI_API_KEY` set to any value, because the Gemini client is created at import time; Gemini itself is not called. |
| `python -m tests.test_source_registry` | Source lookup is case- and whitespace-insensitive, and unknown companies return no sources |
| `python -m tests.test_company_sources` | Source retrieval returns the URL and page content |

**Live checks.** These need `backend/.env`, and they call real services.

| Command | Needs |
|---------|-------|
| `python -m tests.test_connection` | PostgreSQL |
| `python -m tests.test_sources` | Internet access |
| `python -m tests.test_real_sources` | Internet access |
| `python -m tests.test_gemini` | Gemini API key |
| `python -m tests.test_grounding` | Gemini API key (uses Google Search grounding) |
| `python -m tests.test_research_sources` | Internet access and Gemini API key |

## Development and AI assistance

I designed and wrote the application: the API, database models, migrations, source retrieval and research pipeline, and the original tests.

Before publishing, I used an AI coding assistant (Claude Code, by Anthropic) under my direction for a pre-publication review. The assistant found and fixed a bug where the research endpoint failed to save reports, added the regression test `tests/test_research_endpoint.py`, created `.env.example`, and drafted this README. I reviewed and approved those changes.
