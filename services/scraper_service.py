import httpx
from bs4 import BeautifulSoup
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ScraperService:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    async def scrape_college_info(self, url: str) -> Dict[str, Any]:
        """
        Scrape simple college page information such as Title, Description, and Key headings.
        """
        try:
            async with httpx.AsyncClient(timeout=10.0, headers=self.headers) as client:
                response = await client.get(url, follow_redirects=True)
                if response.status_code != 200:
                    return {
                        "error": f"Failed to fetch site, status code: {response.status_code}",
                        "url": url
                    }
                
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Extract details
                title = soup.title.string.strip() if soup.title else ""
                
                meta_desc = ""
                description_tag = soup.find("meta", attrs={"name": "description"})
                if description_tag and isinstance(description_tag, dict) and "content" in description_tag:
                    meta_desc = description_tag["content"]
                elif description_tag:
                    meta_desc = description_tag.get("content", "")
                
                # Fetch headers
                h1_tags = [h1.get_text().strip() for h1 in soup.find_all("h1")][:5]
                h2_tags = [h2.get_text().strip() for h2 in soup.find_all("h2")][:10]

                return {
                    "url": url,
                    "title": title,
                    "meta_description": meta_desc,
                    "headings_h1": h1_tags,
                    "headings_h2": h2_tags,
                    "status": "success"
                }
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return {
                "error": str(e),
                "url": url,
                "status": "failed"
            }

# Singleton instance
scraper_service = ScraperService()
