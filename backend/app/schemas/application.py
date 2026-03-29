from datetime import datetime

from pydantic import BaseModel


class ApplicationCreate(BaseModel):
    club_id: int
    self_intro: str
    reason: str
    experience: str | None = None


class ApplicationReview(BaseModel):
    status: str  # approved / rejected
    reject_reason: str | None = None


class InterviewNotify(BaseModel):
    interview_time: datetime
    interview_location: str
    interview_notes: str | None = None


class AdmissionDecision(BaseModel):
    status: str  # accepted / not_accepted


class ApplicationResponse(BaseModel):
    id: int
    user_id: int
    club_id: int
    status: str
    self_intro: str
    reason: str
    experience: str | None = None
    reject_reason: str | None = None
    interview_time: datetime | None = None
    interview_location: str | None = None
    interview_notes: str | None = None
    created_at: datetime
    updated_at: datetime
    # 关联信息
    user_name: str | None = None
    user_student_id: str | None = None
    user_college: str | None = None
    club_name: str | None = None

    model_config = {"from_attributes": True}


class ApplicationListResponse(BaseModel):
    items: list[ApplicationResponse]
    total: int
