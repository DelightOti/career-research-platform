from pydantic import BaseModel
from pydantic import ConfigDict
from datetime import datetime


class CompanyCreate(BaseModel):
    name: str
    industry: str | None = None
    website: str | None = None

class CompanyResponse(BaseModel):
    id: int
    name: str
    industry: str | None = None
    website: str | None = None

    model_config = ConfigDict(from_attributes=True)

class CompanyResearchCreate(BaseModel):
    topic: str

class CompanyResearchResponse(BaseModel):
    id: int
    company_id: int
    topic: str
    content: str | None = None
    sources: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)