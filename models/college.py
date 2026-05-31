from pydantic import BaseModel, Field
from typing import Optional, Dict
from uuid import UUID
from datetime import datetime

class VibeScores(BaseModel):
    chill: float = Field(default=3.0, ge=1.0, le=5.0)
    academic_pressure: float = Field(default=3.0, ge=1.0, le=5.0)
    sports_culture: float = Field(default=3.0, ge=1.0, le=5.0)
    campus_aesthetics: float = Field(default=3.0, ge=1.0, le=5.0)
    party_scene: float = Field(default=3.0, ge=1.0, le=5.0)

class CollegeBase(BaseModel):
    name: str
    acronym: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    established_year: Optional[int] = None
    website: Optional[str] = None
    vibe_scores: Optional[VibeScores] = None
    overall_rating: float = 0.0
    image_url: Optional[str] = None

class CollegeCreate(CollegeBase):
    pass

class College(CollegeBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
