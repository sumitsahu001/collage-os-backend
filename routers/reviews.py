from fastapi import APIRouter, HTTPException
from typing import List
from uuid import UUID, uuid4
from datetime import datetime

from ..models.review import Review, ReviewCreate
from ..services.gemini_service import gemini_service
from ..services.rag_service import rag_service

router = APIRouter(prefix="/api/reviews", tags=["Reviews"])

MOCK_REVIEWS = [
    {
        "id": UUID("aa111111-1111-1111-1111-111111111111"),
        "college_id": UUID("11111111-1111-1111-1111-111111111111"),
        "student_name": "Aman Sharma",
        "rating": 5,
        "review_text": "MANIT has the best campus life in MP! The hostels are old but the vibe is unmatched. Fest season is crazy, and there are absolutely no restrictions on movement inside campus after first year.",
        "vibe_ratings": {"chill": 5.0, "academic_pressure": 3.0, "sports_culture": 5.0, "campus_aesthetics": 4.0, "party_scene": 4.0},
        "created_at": datetime.now()
    },
    {
        "id": UUID("bb222222-2222-2222-2222-222222222222"),
        "college_id": UUID("22222222-2222-2222-2222-222222222222"),
        "student_name": "Shruti Sen",
        "rating": 4,
        "review_text": "Academia at IISER is tough. Lab facilities are world-class, but keep in mind that this is purely for science lovers. The campus in Bhauri is absolutely beautiful and quiet.",
        "vibe_ratings": {"chill": 3.0, "academic_pressure": 5.0, "sports_culture": 2.0, "campus_aesthetics": 5.0, "party_scene": 2.0},
        "created_at": datetime.now()
    }
]

@router.get("/{college_id}", response_model=List[Review])
async def list_reviews(college_id: UUID):
    """
    Get all student reviews for a particular college in Bhopal.
    """
    if rag_service.supabase:
        try:
            response = rag_service.supabase.table("reviews").select("*").eq("college_id", str(college_id)).execute()
            return response.data
        except Exception as e:
            # Fallback to local
            pass
            
    # Mock fallback
    return [r for r in MOCK_REVIEWS if r["college_id"] == college_id]

@router.post("/", response_model=Review)
async def create_review(review: ReviewCreate):
    """
    Submit a student review. Generates Gemini embedding for the review text.
    """
    # Generate review embedding
    embedding = await gemini_service.get_embedding(review.review_text)
    
    new_id = uuid4()
    new_created = datetime.now()
    
    review_data = review.model_dump()
    review_data["vibe_ratings"] = review.vibe_ratings.model_dump() if review.vibe_ratings else {}
    
    if rag_service.supabase:
        try:
            db_data = {
                **review_data,
                "id": str(new_id),
                "college_id": str(review.college_id),
                "created_at": new_created.isoformat(),
                "embedding": embedding
            }
            response = rag_service.supabase.table("reviews").insert(db_data).execute()
            
            # TODO: Add trigger or logic to update average college rating and average vibe scores in database.
            
            if response.data:
                return response.data[0]
        except Exception as e:
            # Fallback to local cache
            pass

    # Save mock review
    mock_item = {
        **review_data,
        "id": new_id,
        "created_at": new_created
    }
    MOCK_REVIEWS.append(mock_item)
    
    # TODO: Calculate new average rating locally for mocks
    
    return mock_item
