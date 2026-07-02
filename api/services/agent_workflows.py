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
CACHE_VERSION = "v4_serverless_fastpath"


class AgentWorkflows:
    def __init__(self):
        self.fetch_semaphore = asyncio.Semaphore(settings.max_concurrent_fetches)

    async def _safe_fetch(self, url: str) -> str:
        async with self.fetch_semaphore:
            try:
                return await tinyfish_client.fetch(url)
            except Exception as e:
                logger.error(f"Failed to fetch {url}: {e}")
                return ""

    @staticmethod
    def _snippet_from_search_result(result: Dict[str, Any]) -> str:
        for key in ("snippet", "description", "content", "text", "summary"):
            value = result.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return ""

    async def process_query(self, query: str, query_type: QueryType) -> QueryResponse:
        cache_key = f"{CACHE_VERSION}:{query_type.value}:{query}"
        now = time.time()

        if cache_key in _async_cache:
            cache_entry = _async_cache[cache_key]
            if now < cache_entry["expires_at"]:
                logger.info(f"Cache hit for query: {query}")
                return cache_entry["result"]
            else:
                del _async_cache[cache_key]

        logger.info(f"Processing new query: '{query}' (Type: {query_type.value})")

        search_results = await tinyfish_client.search(
            query=query, limit=settings.search_result_limit
        )
        if not search_results:
            logger.warning(f"No search results found for query: {query}")
            return QueryResponse(
                status="no_results",
                results=[],
                analysis="No relevant information could be found for the given query.",
                query_type=query_type,
            )

        urls = [
            result.get("url")
            for result in search_results
            if isinstance(result, dict) and result.get("url")
        ]
        titles = [
            result.get("title", "Unknown Source")
            for result in search_results
            if isinstance(result, dict)
        ][: len(urls)]

        valid_contents = []
        valid_urls = []

        if settings.use_search_snippets_only:
            logger.info(
                "Using search-snippet fast path (skip full fetch) for serverless runtime"
            )
            for result in search_results:
                if not isinstance(result, dict):
                    continue
                url = result.get("url")
                if not url:
                    continue
                title = result.get("title", "Unknown Source")
                snippet = self._snippet_from_search_result(result)
                if not snippet:
                    continue
                valid_contents.append(
                    f"Source: {title} ({url})\nSnippet:\n{snippet[:2500]}"
                )
                valid_urls.append(url)
        else:
            logger.info(f"Fetching {len(urls)} URLs concurrently...")
            fetch_tasks = [self._safe_fetch(url) for url in urls]
            fetched_contents = await asyncio.gather(*fetch_tasks)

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
                analysis="Could not extract content from the underlying sources.",
                query_type=query_type,
            )

        logger.info("Synthesizing results with LLM...")
        report = await llm_client.synthesize(
            context=combined_context, query=query, query_type=query_type
        )

        headline = report.headline or f"Intelligence: {query[:60]}"
        summary = report.executive_summary or headline

        final_response = QueryResponse(
            status="success",
            results=[
                IntelligenceResult(
                    title=headline,
                    summary=summary,
                    structured=report,
                    source_urls=valid_urls,
                    confidence_score=0.9,
                )
            ],
            analysis=report.recommendation or "Analysis complete.",
            query_type=query_type,
        )

        _async_cache[cache_key] = {
            "result": final_response,
            "expires_at": time.time() + CACHE_TTL,
        }

        logger.info("Workflow complete. Returning results.")
        return final_response


agent_workflows = AgentWorkflows()
