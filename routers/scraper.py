from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from ..services.scraper_service import scraper_service

router = APIRouter(prefix="/api/scraper", tags=["Scraper"])

class ScrapeRequest(BaseModel):
    url: str

@router.post("/scrape")
async def run_scraper(request: ScrapeRequest):
    """
    Trigger the web scraper on a college page URL to extract meta info.
    """
    url_str = str(request.url)
    if not url_str.startswith("http://") and not url_str.startswith("https://"):
        raise HTTPException(status_code=400, detail="Invalid URL format. Must start with http or https.")
        
    result = await scraper_service.scrape_college_info(url_str)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
        
    return result
