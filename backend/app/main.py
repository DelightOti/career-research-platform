import json

from fastapi import FastAPI, HTTPException
from app.database import SessionLocal
from app.models import Company, CompanyResearch
from app.schemas import CompanyCreate, CompanyResponse, CompanyResearchCreate, CompanyResearchResponse
from app.services.research_service import generate_company_research

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Career Research API is running!"}


@app.post("/companies")
def create_company(company: CompanyCreate):
    with SessionLocal() as db:

        existing_company = db.query(Company).filter(
            Company.name == company.name
        ).first()

        if existing_company:
            raise HTTPException(
                status_code=409,
                detail="Company already exists"
            )

        new_company = Company(
            name=company.name,
            industry=company.industry,
            website=company.website
        )

        db.add(new_company)
        db.commit()
        db.refresh(new_company)

        return {
            "message": "Company saved successfully!",
            "id": new_company.id,
            "name": new_company.name
        }

@app.get("/companies", response_model=list[CompanyResponse])
def get_companies():
    with SessionLocal() as db:
        companies = db.query(Company).all()
        return companies

@app.get("/companies/{company_id}", response_model=CompanyResponse)
def get_company(company_id: int):
    with SessionLocal() as db:
        company = db.query(Company).filter(
            Company.id == company_id
        ).first()

        if company is None:
            raise HTTPException(
                status_code=404,
                detail="Company not found"
            )

        return company  

@app.post("/companies/{company_id}/research")
def create_research(company_id: int, research: CompanyResearchCreate):
    with SessionLocal() as db:

        # Step 1: Find the company
        company = db.query(Company).filter(
            Company.id == company_id
        ).first()

        if company is None:
            raise HTTPException(
                status_code=404,
                detail="Company not found"
            )

        # Step 2: Generate research content
        # Returns {"content": <report text>, "sources": [<url>, ...]}
        research_result = generate_company_research(
            company.name,
            research.topic
        )

        # Step 3: Create a research record
        # The sources column is Text, so the URL list is stored as a JSON array.
        new_research = CompanyResearch(
            company_id=company_id,
            topic=research.topic,
            content=research_result["content"],
            sources=json.dumps(research_result["sources"])
        )

        # Step 4: Save it to PostgreSQL
        db.add(new_research)
        db.commit()
        db.refresh(new_research)

        return {
            "id": new_research.id,
            "company_id": new_research.company_id,
            "topic": new_research.topic,
            "content": new_research.content,
            "sources": research_result["sources"]
        }

@app.get(
    "/companies/{company_id}/research",
    response_model=list[CompanyResearchResponse]
)
def get_company_research(company_id: int):
    with SessionLocal() as db:
        company = db.query(Company).filter(
            Company.id == company_id
        ).first()

        if company is None:
            raise HTTPException(
                status_code=404,
                detail="Company not found"
            )

        research = db.query(CompanyResearch).filter(
            CompanyResearch.company_id == company_id
        ).all()

        return research