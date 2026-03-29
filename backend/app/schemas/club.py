from datetime import datetime

from pydantic import BaseModel


class ClubCreate(BaseModel):
    name: str
    description: str
    summary: str
    logo_url: str | None = None
    category: str
    contact_info: str | None = None
    tags: list[str] = []


class ClubUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    summary: str | None = None
    logo_url: str | None = None
    category: str | None = None
    contact_info: str | None = None
    tags: list[str] | None = None


class RecruitmentUpdate(BaseModel):
    recruitment_status: str
    recruitment_desc: str | None = None
    recruitment_quota: int | None = None
    recruitment_deadline: datetime | None = None


class ClubResponse(BaseModel):
    id: int
    name: str
    description: str
    summary: str
    logo_url: str | None = None
    category: str
    contact_info: str | None = None
    recruitment_status: str
    recruitment_desc: str | None = None
    recruitment_quota: int | None = None
    recruitment_deadline: datetime | None = None
    organizer_id: int | None = None
    tags: list[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ClubListResponse(BaseModel):
    items: list[ClubResponse]
    total: int
    page: int
    page_size: int
