from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.user_tag import UserTag
from app.schemas.user import (
    UserRegister, UserLogin, TokenResponse, UserResponse,
    UserProfileUpdate, UserTagsUpdate,
)
from app.services.auth_service import register_user, authenticate_user
from app.services.recommend_service import clear_user_cache
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    try:
        user = await register_user(
            db,
            username=data.username,
            password=data.password,
            name=data.name,
            student_id=data.student_id,
            college=data.college,
            grade=data.grade,
            phone=data.phone,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return _user_to_response(user)


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        user, token = await authenticate_user(db, data.username, data.password)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    return TokenResponse(access_token=token, user=_user_to_response(user))


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return _user_to_response(current_user)


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)

    # 如果 bio 变了，清除推荐缓存
    if data.bio is not None:
        await clear_user_cache(db, current_user.id)

    await db.commit()
    await db.refresh(current_user)
    return _user_to_response(current_user)


@router.put("/tags", response_model=UserResponse)
async def update_tags(
    data: UserTagsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 删除旧标签
    for old_tag in current_user.tags:
        await db.delete(old_tag)
    await db.flush()

    # 添加新标签
    for tag_name in data.tags:
        db.add(UserTag(user_id=current_user.id, tag=tag_name))

    # 清除推荐缓存
    await clear_user_cache(db, current_user.id)

    await db.commit()
    await db.refresh(current_user)
    return _user_to_response(current_user)


def _user_to_response(user: User) -> UserResponse:
    tags = [t.tag for t in user.tags] if user.tags else []
    return UserResponse(
        id=user.id,
        username=user.username,
        name=user.name,
        student_id=user.student_id,
        college=user.college,
        grade=user.grade,
        phone=user.phone,
        role=user.role,
        bio=user.bio,
        avatar_url=user.avatar_url,
        tags=tags,
        created_at=user.created_at,
    )
