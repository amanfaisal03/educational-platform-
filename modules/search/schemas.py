from pydantic import BaseModel


class SearchResult(BaseModel):
    id: int
    type: str
    title: str
    score: float | None

class SearchResponse(BaseModel):
    results: list[SearchResult]
    total: int
    page: int
    per_page: int
    total_pages: int