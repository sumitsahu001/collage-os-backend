import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from routers import colleges, reviews, ai, scraper

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CollegeOS Bhopal Backend",
    description="IMDB-style college discovery and recommendation platform APIs",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(colleges.router)
app.include_router(reviews.router)
app.include_router(ai.router)
app.include_router(scraper.router)

@app.get("/")
def health_check():
    """
    Base health check route.
    """
    return {
        "status": "healthy",
        "app": "CollegeOS Bhopal API Gateway",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
