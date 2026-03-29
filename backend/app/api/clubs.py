from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.club import ClubResponse, ClubListResponse, ClubUpdate, RecruitmentUpdate
from app.services.club_service import get_clubs, get_club_by_id, update_club
from app.api.deps import get_current_user, require_role

router = APIRouter(prefix="/api/clubs", tags=["社团"])


@router.get("", response_model=ClubListResponse)
async def list_clubs(
    category: str | None = Query(None, description="分类筛选"),
    status: str | None = Query(None, description="招新状态筛选"),
    keyword: str | None = Query(None, description="关键词搜索"),
    tag: str | None = Query(None, description="标签筛选"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await get_clubs(
        db, category=category, status=status, keyword=keyword, tag=tag,
        page=page, page_size=page_size,
    )
    return ClubListResponse(
        items=[_club_to_response(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{club_id}", response_model=ClubResponse)
async def get_club(
    club_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    club = await get_club_by_id(db, club_id)
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")
    return _club_to_response(club)


@router.put("/{club_id}", response_model=ClubResponse)
async def update_club_info(
    club_id: int,
    data: ClubUpdate,
    current_user: User = Depends(require_role(["organizer", "admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    club = await get_club_by_id(db, club_id)
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")

    # 组织者只能编辑自己管理的社团
    if current_user.role == "organizer" and club.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="你只能编辑自己管理的社团")

    updated = await update_club(db, club, **data.model_dump(exclude_unset=True))
    return _club_to_response(updated)


@router.put("/{club_id}/recruitment", response_model=ClubResponse)
async def update_recruitment(
    club_id: int,
    data: RecruitmentUpdate,
    current_user: User = Depends(require_role(["organizer", "admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    club = await get_club_by_id(db, club_id)
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")

    if current_user.role == "organizer" and club.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="你只能管理自己的社团招新")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(club, field, value)

    await db.commit()
    await db.refresh(club)
    return _club_to_response(await get_club_by_id(db, club.id))


def _club_to_response(club) -> ClubResponse:
    tags = [t.tag for t in club.tags] if club.tags else []
    return ClubResponse(
        id=club.id,
        name=club.name,
        description=club.description,
        summary=club.summary,
        logo_url=club.logo_url,
        category=club.category,
        contact_info=club.contact_info,
        recruitment_status=club.recruitment_status,
        recruitment_desc=club.recruitment_desc,
        recruitment_quota=club.recruitment_quota,
        recruitment_deadline=club.recruitment_deadline,
        organizer_id=club.organizer_id,
        tags=tags,
        created_at=club.created_at,
    )
