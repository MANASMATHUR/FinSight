import asyncio
import time
from typing import List, Dict, Any
from api.models.schemas import IntelligenceResult, QueryResponse, QueryType
from api.services.tinyfish_client import tinyfish_client
from api.services.llm_client import llm_client
from api.core.logger import logger
from api.core.config import settings

_async_cache: Dict[str, Any] = {}
CACHE_TTL = 3600

class AgentWorkflows:
    def __init__(self):
        # Limit concurrent TinyFish Fetch calls to avoid blowing up the API
        self.fetch_semaphore = asyncio.Semaphore(settings.max_concurrent_fetches)

    async def _safe_fetch(self, url: str) -> str:
        async with self.fetch_semaphore:
            try:
                return await tinyfish_client.fetch(url)
            except Exception as e:
                logger.error(f"Failed to fetch {url}: {e}")
                return ""

    async def process_query(self, query: str, query_type: QueryType) -> QueryResponse:
        cache_key = f"{query_type.value}:{query}"
        now = time.time()
        
        if cache_key in _async_cache:
            cache_entry = _async_cache[cache_key]
            if now < cache_entry["expires_at"]:
                logger.info(f"Cache hit for query: {query}")
                return cache_entry["result"]
            else:
                del _async_cache[cache_key]

        logger.info(f"Processing new query: '{query}' (Type: {query_type.value})")

        # 1. Search
        search_results = await tinyfish_client.search(query=query, limit=3)
        if not search_results:
            logger.warning(f"No search results found for query: {query}")
            return QueryResponse(
                status="no_results",
                results=[],
                analysis="No relevant information could be found for the given query."
            )

        urls = [result.get("url") for result in search_results if result.get("url")]
        titles = [result.get("title", "Unknown Source") for result in search_results]

        # 2. Concurrent Fetch with Semaphore
        logger.info(f"Fetching {len(urls)} URLs concurrently...")
        fetch_tasks = [self._safe_fetch(url) for url in urls]
        fetched_contents = await asyncio.gather(*fetch_tasks)

        valid_contents = []
        valid_urls = []
        
        for i, content in enumerate(fetched_contents):
            if content:
                valid_contents.append(f"Source: {titles[i]} ({urls[i]})\nContent:\n{content[:15000]}")
                valid_urls.append(urls[i])

        combined_context = "\n\n---\n\n".join(valid_contents)

        if not combined_context.strip():
            logger.error("All fetch attempts failed. Cannot proceed with synthesis.")
            return QueryResponse(
                status="fetch_failed",
                results=[],
                analysis="Could not extract content from the underlying sources."
            )

        # 3. Synthesize
        logger.info("Synthesizing results with LLM...")
        synthesis = await llm_client.synthesize(context=combined_context, query=query)

        final_response = QueryResponse(
            status="success",
            results=[
                IntelligenceResult(
                    title=f"Analysis for: {query}",
                    summary=synthesis,
                    source_urls=valid_urls,
                    confidence_score=0.9
                )
            ],
            analysis="Synthesis complete. See summary for details."
        )

        _async_cache[cache_key] = {
            "result": final_response,
            "expires_at": time.time() + CACHE_TTL
        }
        
        logger.info("Workflow complete. Returning results.")
        return final_response

agent_workflows = AgentWorkflows()
