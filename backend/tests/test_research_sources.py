
from app.services.research_service import generate_company_research
from google.genai.errors import ServerError

try:
    result = generate_company_research(
        company_name="Microsoft",
        topic="Artificial Intelligence"
    )

    print(result)

except ServerError as error:
    if error.code == 503:
        print("Gemini is temporarily unavailable. Try again later.")
    else:
        raise
X