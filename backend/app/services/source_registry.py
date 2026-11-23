
COMPANY_SOURCES = {
    "microsoft": [
        "https://www.microsoft.com/en-us/research/"
    ],
    "ibm": [
        "https://research.ibm.com/"
    ],
    "google": [
        "https://research.google/"
    ]
}


def get_company_sources(company_name: str) -> list[str]:
    return COMPANY_SOURCES.get(company_name.lower().strip(), [])
