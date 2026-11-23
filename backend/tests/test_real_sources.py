
from app.services.source_service import fetch_company_sources

sources = fetch_company_sources("IBM")

if sources:
    print(f"SUCCESS: Retrieved {len(sources)} source(s)")

    for source in sources:
        print("\nURL:", source["url"])
        print("CONTENT:", source["content"][:500])
else:
    print("No accessible sources found.")
