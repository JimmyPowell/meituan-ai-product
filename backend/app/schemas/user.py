from datetime import datetime

from pydantic import BaseModel


class UserRegister(BaseModel):
    username: str
    password: str
    name: str
    student_id: str
    college: str
    grade: str
    phone: str


class UserLogin(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    username: str
    name: str
    student_id: str
    college: str
    grade: str
    phone: str
    role: str
    bio: str | None = None
    avatar_url: str | None = None
    tags: list[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class UserProfileUpdate(BaseModel):
    name: str | None = None
    college: str | None = None
    grade: str | None = None
    phone: str | None = None
    bio: str | None = None
    avatar_url: str | None = None


class UserTagsUpdate(BaseModel):
    tags: list[str]


class UserRoleUpdate(BaseModel):
    role: str
