"""Data shapes shared by the API, the qualifier and storage."""

from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class LeadIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    company: Optional[str] = Field(default=None, max_length=160)
    website: Optional[str] = Field(default=None, max_length=300)
    phone: Optional[str] = Field(default=None, max_length=40)
    budget: Optional[str] = Field(default=None, max_length=60)
    timeline: Optional[str] = Field(default=None, max_length=60)
    message: str = Field(min_length=1, max_length=5000)
    source: Optional[str] = Field(default="website", max_length=60)


class Qualification(BaseModel):
    score: int = Field(ge=0, le=100, description="0 = spam, 100 = perfect-fit buyer ready now")
    tier: Literal["hot", "warm", "cold", "spam"]
    intent: str = Field(description="What the lead wants, in one short line")
    reasons: list[str] = Field(description="2-4 short reasons behind the score")
    next_action: str = Field(description="The single best next step for the sales team")
    followup_subject: str
    followup_body: str = Field(description="A short, personal follow-up email draft")


class LeadOut(BaseModel):
    id: int
    created_at: str
    lead: LeadIn
    qualification: Qualification
    qualified_by: Literal["ai", "rules"]
