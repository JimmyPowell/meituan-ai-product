from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.club import Club
from app.models.application import Application
from app.schemas.user import UserResponse, UserRoleUpdate
from app.schemas.club import ClubCreate, ClubResponse, ClubListResponse
from app.schemas.admin import AssignOrganizerRequest, StatsResponse
from app.services.club_service import create_club, get_club_by_id, get_clubs, delete_club
from app.api.deps import require_role
from app.api.auth import _user_to_response
from app.api.clubs import _club_to_response

router = APIRouter(prefix="/api/admin", tags=["管理后台"])


@router.get("/users", response_model=list[UserResponse])
async def list_users(
    keyword: str | None = Query(None),
    role: str | None = Query(None),
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    query = select(User)
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.where(User.name.ilike(like_pattern) | User.student_id.ilike(like_pattern))
    if role:
        query = query.where(User.role == role)

    result = await db.execute(query.order_by(User.created_at.desc()))
    users = result.scalars().all()
    return [_user_to_response(u) for u in users]


@router.put("/users/{user_id}/role", response_model=UserResponse)
async def assign_role(
    user_id: int,
    data: UserRoleUpdate,
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    valid_roles = ["student", "organizer", "admin"]
    if data.role not in valid_roles:
        raise HTTPException(status_code=400, detail=f"角色只能是 {valid_roles}")

    # 只有超管能分配管理员角色
    if data.role == "admin" and current_user.role != "super_admin":
        raise HTTPException(status_code=403, detail="只有超级管理员可以分配管理员角色")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if user.role == "super_admin":
        raise HTTPException(status_code=400, detail="不能修改超级管理员的角色")

    user.role = data.role
    await db.commit()
    await db.refresh(user)
    return _user_to_response(user)


@router.post("/clubs", response_model=ClubResponse, status_code=201)
async def create_new_club(
    data: ClubCreate,
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    club = await create_club(db, **data.model_dump())
    return _club_to_response(club)


@router.delete("/clubs/{club_id}")
async def remove_club(
    club_id: int,
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    club = await get_club_by_id(db, club_id)
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")
    await delete_club(db, club)
    return {"message": "社团已删除"}


@router.put("/clubs/{club_id}/organizer", response_model=ClubResponse)
async def assign_organizer(
    club_id: int,
    data: AssignOrganizerRequest,
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    club = await get_club_by_id(db, club_id)
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")

    # 检查用户存在
    result = await db.execute(select(User).where(User.id == data.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 自动提升角色为 organizer
    if user.role == "student":
        user.role = "organizer"

    club.organizer_id = data.user_id
    await db.commit()
    return _club_to_response(await get_club_by_id(db, club.id))


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    current_user: User = Depends(require_role(["admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    # 用户总数
    total_users = (await db.execute(select(func.count()).select_from(User))).scalar()

    # 社团总数
    total_clubs = (await db.execute(select(func.count()).select_from(Club))).scalar()

    # 报名总数
    total_applications = (await db.execute(select(func.count()).select_from(Application))).scalar()

    # 录取数
    total_accepted = (await db.execute(
        select(func.count()).select_from(Application).where(Application.status == "accepted")
    )).scalar()

    # 招新中/已结束
    clubs_recruiting = (await db.execute(
        select(func.count()).select_from(Club).where(Club.recruitment_status == "open")
    )).scalar()
    clubs_closed = (await db.execute(
        select(func.count()).select_from(Club).where(Club.recruitment_status == "closed")
    )).scalar()

    # 各状态报名数
    status_counts = {}
    for s in ["pending", "approved", "rejected", "interview_notified", "accepted", "not_accepted"]:
        count = (await db.execute(
            select(func.count()).select_from(Application).where(Application.status == s)
        )).scalar()
        status_counts[s] = count

    # Top 社团（按报名数排行）
    top_result = await db.execute(
        select(Club.id, Club.name, func.count(Application.id).label("count"))
        .join(Application, Application.club_id == Club.id, isouter=True)
        .group_by(Club.id)
        .order_by(func.count(Application.id).desc())
        .limit(10)
    )
    top_clubs = [{"id": r[0], "name": r[1], "application_count": r[2]} for r in top_result.all()]

    return StatsResponse(
        total_users=total_users,
        total_clubs=total_clubs,
        total_applications=total_applications,
        total_accepted=total_accepted,
        clubs_recruiting=clubs_recruiting,
        clubs_closed=clubs_closed,
        applications_by_status=status_counts,
        top_clubs=top_clubs,
    )
