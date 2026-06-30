import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from api.models.schemas import QueryRequest, QueryResponse, QueryType
from api.services.agent_workflows import agent_workflows
from api.core.logger import logger
import openai

app = FastAPI(title="FinSight Vietnam API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled exception during request to {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "INTERNAL_SERVER_ERROR", "message": "An unexpected error occurred."}}
    )

@app.exception_handler(httpx.RequestError)
async def httpx_request_exception_handler(request: Request, exc: httpx.RequestError):
    logger.error(f"Upstream API network error: {exc}")
    return JSONResponse(
        status_code=502,
        content={"error": {"code": "BAD_GATEWAY", "message": "Failed to communicate with an upstream service (TinyFish)."}}
    )

@app.exception_handler(openai.APIError)
async def openai_exception_handler(request: Request, exc: openai.APIError):
    logger.error(f"OpenAI API Error: {exc}")
    return JSONResponse(
        status_code=502,
        content={"error": {"code": "LLM_ERROR", "message": "Failed to generate synthesis from the LLM."}}
    )

@app.get("/")
def read_root():
    return {"message": "Welcome to FinSight Vietnam API. Go to /docs for documentation."}

@app.post("/api/v1/intelligence/query", response_model=QueryResponse)
async def query_intelligence(request: QueryRequest):
    logger.info(f"Received query request: {request.query_type}")
    response = await agent_workflows.process_query(
        query=request.query,
        query_type=request.query_type
    )
    return response
@app.get("/api/v1/intelligence/query")
async def get_intelligence_query(query: str, query_type: str = "general"):
    """Legacy GET endpoint for quick testing"""
    logger.info(f"Received GET query request: {query_type}")
    response = await agent_workflows.process_query(
        query=query,
        query_type=QueryType(query_type) if query_type in [q.value for q in QueryType] else QueryType.GENERAL
    )
    return response

@app.get("/api/v1/swarm/feed")
async def get_swarm_feed():
    """
    Returns recent activity logs of the TinyFish agents.
    In a fully productionized system, this would stream from a log aggregator (e.g. Datadog/Elastic).
    For now, we fetch the recent cache keys to show what agents are currently processing.
    """
    # Exposing internal cache keys as 'active tasks' for the swarm feed
    from api.services.agent_workflows import _async_cache
    import time
    
    active_tasks = []
    for key, val in _async_cache.items():
        time_left = int(val["expires_at"] - time.time())
        if time_left > 0:
            active_tasks.append({
                "agent_id": f"Agent-{hash(key) % 1000:03d}",
                "task": f"Monitoring {key.split(':')[0]}",
                "target": key.split(':')[1],
                "status": "cached",
                "expires_in": time_left
            })
            
    # Add a real-time 'current query' if we had a global state, but for now we can just return the cache
    return {"feed": active_tasks}

@app.get("/api/v1/market/ticker")
async def get_market_ticker():
    """
    Fetches real-time rent indices or pricing data for the ticker tape.
    """
    # Trigger a real query to TinyFish for HCMC and Hanoi rent averages
    response_hcmc = await agent_workflows.process_query(
        query="Current average commercial real estate rent per square meter in Ho Chi Minh City District 1",
        query_type=QueryType.REAL_ESTATE
    )
    
    response_hanoi = await agent_workflows.process_query(
        query="Current average commercial real estate rent per square meter in Hanoi Hoan Kiem District",
        query_type=QueryType.REAL_ESTATE
    )
    
    return {
        "ticker_data": [
            {"label": "HCMC D1 RENT", "value": response_hcmc.results[0].summary[:50] if response_hcmc.results else "Fetching..."},
            {"label": "HANOI HOAN KIEM RENT", "value": response_hanoi.results[0].summary[:50] if response_hanoi.results else "Fetching..."}
        ]
    }

@app.get("/api/v1/market/radar")
async def get_market_radar(industry: str = "mobility"):
    """
    Fetches structured data for the competitor radar chart.
    """
    if industry.lower() == "mobility":
        query = "Compare current base fares and per-km pricing for Grab, Be, and Xanh SM in Vietnam"
        q_type = QueryType.MOBILITY
    elif industry.lower() == "real_estate":
        query = "Compare average office rental yields in HCMC vs Hanoi vs Da Nang"
        q_type = QueryType.REAL_ESTATE
    else:
        query = "Compare top 3 competitors in Vietnam for " + industry
        q_type = QueryType.GENERAL
        
    response = await agent_workflows.process_query(query=query, query_type=q_type)
    
    # In a perfect world, the LLM synthesis would return strict JSON.
    # We will pass the raw synthesis to the frontend to visualize or parse.
    return {
        "industry": industry,
        "synthesis": response.results[0].summary if response.results else "No data available."
    }
