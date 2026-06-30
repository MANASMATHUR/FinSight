from pydantic import BaseModel, Field, constr
from typing import List, Optional
from enum import Enum

class QueryType(str, Enum):
    SME_LOAN = "sme_loan"
    REGULATORY = "regulatory"
    COMPETITOR = "competitor"
    REAL_ESTATE = "real_estate"
    MOBILITY = "mobility"
    GENERAL = "general"

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500, description="The user's natural language query")
    query_type: QueryType = Field(..., description="Type of query: 'sme_loan', 'regulatory', or 'competitor'")

class IntelligenceResult(BaseModel):
    title: str = Field(..., description="Title of the finding")
    summary: str = Field(..., description="Synthesized summary from the LLM")
    source_urls: List[str] = Field(default_factory=list, description="URLs used for the synthesis")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score")

class QueryResponse(BaseModel):
    status: str = Field(default="success")
    results: List[IntelligenceResult]
    analysis: str = Field(..., description="Overall market analysis based on the results")
