import os
import logging
from typing import List, Dict, Any
from supabase import create_client, Client
from .gemini_service import gemini_service
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

supabase_url = os.getenv("NEXT_PUBLIC_SUPABASE_URL") or os.getenv("SUPABASE_URL")
supabase_key = os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY") or os.getenv("SUPABASE_KEY")

class RAGService:
    def __init__(self):
        if supabase_url and supabase_key:
            try:
                self.supabase: Client = create_client(supabase_url, supabase_key)
                logger.info("Supabase client initialized in RAGService.")
            except Exception as e:
                self.supabase = None
                logger.error(f"Error initializing Supabase client in RAGService: {e}")
        else:
            self.supabase = None
            logger.warning("Supabase URL or Key not set. RAGService running in mock fallback mode.")

    async def get_recommended_colleges(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Generate query embedding and perform vector search on Supabase colleges.
        """
        if not self.supabase:
            logger.warning("RAG vector search skipped (Supabase client not initialized). Returning mock colleges.")
            return self._get_mock_vector_search(query, limit)

        try:
            # Generate embedding using Gemini
            query_embedding = await gemini_service.get_embedding(query)
            
            # Execute database RPC match_colleges
            response = self.supabase.rpc("match_colleges", {
                "query_embedding": query_embedding,
                "match_threshold": 0.3,
                "match_count": limit
            }).execute()

            if response.data:
                return response.data
            return []
        except Exception as e:
            logger.error(f"Error executing vector match_colleges RAG: {e}")
            return self._get_mock_vector_search(query, limit)

    def _get_mock_vector_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """
        Fallback mock search results.
        """
        mock_colleges = [
            {
                "id": "11111111-1111-1111-1111-111111111111",
                "name": "Maulana Azad National Institute of Technology",
                "acronym": "MANIT Bhopal",
                "description": "Massive campus, engineering excellence, high chill vibe.",
                "location": "Link Road 3, Bhopal",
                "established_year": 1960,
                "website": "https://www.manit.ac.in",
                "vibe_scores": {"chill": 4.5, "academic_pressure": 3.8, "sports_culture": 4.2, "campus_aesthetics": 4.0, "party_scene": 3.5},
                "overall_rating": 4.2,
                "similarity": 0.85
            },
            {
                "id": "22222222-2222-2222-2222-222222222222",
                "name": "Indian Institute of Science Education and Research",
                "acronym": "IISER Bhopal",
                "description": "Autonomous research-focused campus, academic-oriented.",
                "location": "Bhauri, Bhopal",
                "established_year": 2008,
                "website": "https://www.iiserb.ac.in",
                "vibe_scores": {"chill": 3.0, "academic_pressure": 4.8, "sports_culture": 3.0, "campus_aesthetics": 4.8, "party_scene": 2.0},
                "overall_rating": 4.4,
                "similarity": 0.78
            }
        ]
        return mock_colleges[:limit]

# Singleton instance
rag_service = RAGService()
