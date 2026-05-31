from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime
import os

from ..models.college import College, CollegeCreate
from ..services.gemini_service import gemini_service
from ..services.rag_service import rag_service

router = APIRouter(prefix="/api/colleges", tags=["Colleges"])

# Local cache/mock if Supabase is offline
MOCK_COLLEGES = [
    {
        "id": UUID("11111111-1111-1111-1111-111111111111"),
        "name": "Maulana Azad National Institute of Technology",
        "acronym": "MANIT Bhopal",
        "description": "A premier public technical university located in Bhopal, Madhya Pradesh. Known for its massive 650-acre lush green campus, strong engineering culture, and vibrant tech festivals.",
        "location": "Link Road Number 3, Near Kali Mata Mandir, Bhopal, MP 462003",
        "established_year": 1960,
        "website": "https://www.manit.ac.in",
        "vibe_scores": {"chill": 4.5, "academic_pressure": 3.8, "sports_culture": 4.2, "campus_aesthetics": 4.0, "party_scene": 3.5},
        "overall_rating": 4.2,
        "image_url": "https://images.unsplash.com/photo-1562774053-701939374585?q=80&w=800&auto=format&fit=crop",
        "created_at": datetime.now()
    },
    {
        "id": UUID("22222222-2222-2222-2222-222222222222"),
        "name": "Indian Institute of Science Education and Research",
        "acronym": "IISER Bhopal",
        "description": "An autonomous public research university established by the Ministry of Education. Highly research-oriented, offering state-of-the-art labs and a peaceful, academic-focused atmosphere.",
        "location": "Bhauri, Bhopal, MP 462066",
        "established_year": 2008,
        "website": "https://www.iiserb.ac.in",
        "vibe_scores": {"chill": 3.0, "academic_pressure": 4.8, "sports_culture": 3.0, "campus_aesthetics": 4.8, "party_scene": 2.0},
        "overall_rating": 4.4,
        "image_url": "https://images.unsplash.com/photo-1541339907198-e08756dedf3f?q=80&w=800&auto=format&fit=crop",
        "created_at": datetime.now()
    },
    {
        "id": UUID("33333333-3333-3333-3333-333333333333"),
        "name": "Lakshmi Narain College of Technology",
        "acronym": "LNCT Bhopal",
        "description": "One of the oldest and largest private engineering colleges in Madhya Pradesh. Known for structured academic schedules, strict attendance, and strong placements in IT service companies.",
        "location": "Kalchuri Nagar, Raisen Road, Bhopal, MP 462021",
        "established_year": 1994,
        "website": "https://www.lnct.ac.in",
        "vibe_scores": {"chill": 2.2, "academic_pressure": 4.5, "sports_culture": 3.5, "campus_aesthetics": 3.8, "party_scene": 1.5},
        "overall_rating": 3.7,
        "image_url": "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?q=80&w=800&auto=format&fit=crop",
        "created_at": datetime.now()
    },
    {
        "id": UUID("44444444-4444-4444-4444-444444444444"),
        "name": "VIT Bhopal University",
        "acronym": "VIT Bhopal",
        "description": "A private university offering futuristic education with modern styling, coding culture, and fully flexible credit system. Located on the Bhopal-Indore Highway.",
        "location": "Bhopal-Indore Highway, Kothrikalan, Sehore, MP 466114",
        "established_year": 2017,
        "website": "https://vitbhopal.ac.in",
        "vibe_scores": {"chill": 3.8, "academic_pressure": 4.0, "sports_culture": 3.8, "campus_aesthetics": 4.2, "party_scene": 2.5},
        "overall_rating": 3.9,
        "image_url": "https://images.unsplash.com/photo-1592280771190-3e2e4d571952?q=80&w=800&auto=format&fit=crop",
        "created_at": datetime.now()
    }
]

@router.get("/", response_model=List[College])
async def list_colleges(search: Optional[str] = None, min_rating: Optional[float] = None):
    """
    Get all colleges in Bhopal. Optional search by acronym/name and rating filter.
    """
    # If Supabase is active, fetch from it
    if rag_service.supabase:
        try:
            query = rag_service.supabase.table("colleges").select("*")
            if search:
                query = query.ilike("name", f"%{search}%")
            if min_rating:
                query = query.gte("overall_rating", min_rating)
            
            response = query.execute()
            return response.data
        except Exception as e:
            # Log error and fallback to mock list
            pass
            
    # Mock data fallback
    results = MOCK_COLLEGES
    if search:
        results = [c for c in results if search.lower() in c["name"].lower() or (c["acronym"] and search.lower() in c["acronym"].lower())]
    if min_rating:
        results = [c for c in results if c["overall_rating"] >= min_rating]
        
    return results

@router.get("/search", response_model=List[College])
async def search_colleges_vector(query: str = Query(..., description="Semantic search query")):
    """
    Perform vector/RAG search to find colleges matching custom user requirements.
    """
    results = await rag_service.get_recommended_colleges(query, limit=5)
    # Map raw DB fields to College schema if needed
    mapped_results = []
    for r in results:
        mapped_results.append(
            College(
                id=UUID(str(r["id"])),
                name=r["name"],
                acronym=r.get("acronym"),
                description=r.get("description"),
                location=r.get("location"),
                established_year=r.get("established_year"),
                website=r.get("website"),
                vibe_scores=r.get("vibe_scores"),
                overall_rating=float(r.get("overall_rating") or 0.0),
                image_url=r.get("image_url"),
                created_at=r.get("created_at") or datetime.now()
            )
        )
    return mapped_results

@router.get("/{college_id}", response_model=College)
async def get_college(college_id: UUID):
    """
    Get a single college profile by ID.
    """
    if rag_service.supabase:
        try:
            response = rag_service.supabase.table("colleges").select("*").eq("id", str(college_id)).execute()
            if response.data and len(response.data) > 0:
                return response.data[0]
            raise HTTPException(status_code=404, detail="College not found")
        except Exception as e:
            if isinstance(e, HTTPException):
                raise e

    # Fallback mock check
    for c in MOCK_COLLEGES:
        if c["id"] == college_id:
            return c
            
    raise HTTPException(status_code=404, detail="College not found in database or mock list")

@router.post("/", response_model=College)
async def create_college(college: CollegeCreate):
    """
    Create a new college. Generates embeddings on description and saves in Supabase if setup.
    """
    description_text = college.description or college.name
    embedding = await gemini_service.get_embedding(description_text)
    
    new_id = uuid4()
    new_created = datetime.now()
    
    college_data = college.model_dump()
    college_data["vibe_scores"] = college.vibe_scores.model_dump() if college.vibe_scores else {}
    
    if rag_service.supabase:
        try:
            db_data = {
                **college_data,
                "id": str(new_id),
                "created_at": new_created.isoformat(),
                "embedding": embedding
            }
            response = rag_service.supabase.table("colleges").insert(db_data).execute()
            if response.data:
                return response.data[0]
        except Exception as e:
            # Fallback to local
            pass
            
    # Save mock
    mock_item = {
        **college_data,
        "id": new_id,
        "created_at": new_created
    }
    MOCK_COLLEGES.append(mock_item)
    return mock_item
