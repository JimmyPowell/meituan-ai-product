from pydantic import BaseModel


class RecommendItem(BaseModel):
    club_id: int
    club_name: str
    match_score: int
    reason: str
    tags: list[str] = []


class RecommendResponse(BaseModel):
    summary: str = ""
    recommendations: list[RecommendItem]
    cached: bool = False
