import httpx
from typing import Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from api.core.config import settings
from api.core.logger import logger

class TinyFishClient:
    def __init__(self):
        self.api_key = settings.tinyfish_api_key
        self.headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
        self.timeout = settings.timeout_seconds

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        reraise=True
    )
    async def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        url = "https://api.search.tinyfish.ai/search"
        payload = {"query": query, "num_results": limit}
        
        logger.info(f"Initiating TinyFish Search for query: {query}")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=self.headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            results = data.get("results", [])
            logger.info(f"TinyFish Search returned {len(results)} results")
            return results

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
        reraise=True
    )
    async def fetch(self, target_url: str) -> str:
        url = "https://api.fetch.tinyfish.ai/fetch"
        payload = {"url": target_url, "format": "markdown"}
        
        logger.info(f"Initiating TinyFish Fetch for URL: {target_url}")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=self.headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            content = data.get("content", "")
            logger.info(f"TinyFish Fetch successful for URL: {target_url} (Length: {len(content)})")
            return content

tinyfish_client = TinyFishClient()
