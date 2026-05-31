from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime
from .college import VibeScores

class ReviewBase(BaseModel):
    college_id: UUID
    student_name: str = "Anonymous Student"
    rating: int = Field(..., ge=1, le=5)
    review_text: str
    vibe_ratings: Optional[VibeScores] = None

class ReviewCreate(ReviewBase):
    pass

class Review(ReviewBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
