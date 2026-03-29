from pydantic import BaseModel


class AssignOrganizerRequest(BaseModel):
    user_id: int


class StatsResponse(BaseModel):
    total_users: int
    total_clubs: int
    total_applications: int
    total_accepted: int
    clubs_recruiting: int
    clubs_closed: int
    applications_by_status: dict[str, int]
    top_clubs: list[dict]
