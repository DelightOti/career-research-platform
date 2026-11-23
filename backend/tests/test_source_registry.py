
from app.services.source_registry import get_company_sources

assert get_company_sources("IBM") == [
    "https://research.ibm.com/"
]

assert get_company_sources(" MICROSOFT ") == [
    "https://www.microsoft.com/en-us/research/"
]

assert get_company_sources("Unknown Company") == []

print("PASS: Source registry works!")
