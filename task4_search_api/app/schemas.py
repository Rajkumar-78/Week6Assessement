from typing import Literal, Optional

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(5, ge=1, le=20)                       # validation 1-20
    doc_type: Optional[Literal["PDF", "DOCX", "TXT"]] = None
    min_score: Optional[float] = Field(None, ge=-1.0, le=1.0)


class SearchHit(BaseModel):
    source: str
    page: int
    section: str
    score: float
    text: str


class SearchResponse(BaseModel):
    query: str
    count: int
    results: list[SearchHit]
