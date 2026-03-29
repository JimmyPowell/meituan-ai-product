from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.club import Club
from app.schemas.application import (
    ApplicationCreate, ApplicationReview, InterviewNotify,
    AdmissionDecision, ApplicationResponse, ApplicationListResponse,
)
from app.services.application_service import (
    create_application, withdraw_application, get_user_applications, get_club_applications,
    get_application_by_id, review_application,
    send_interview_notification, make_admission_decision,
)
from app.api.deps import get_current_user, require_role

router = APIRouter(prefix="/api/applications", tags=["报名"])


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def submit_application(
    data: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role != "student":
        raise HTTPException(status_code=403, detail="只有学生可以报名")
    try:
        app = await create_application(
            db,
            user_id=current_user.id,
            club_id=data.club_id,
            self_intro=data.self_intro,
            reason=data.reason,
            experience=data.experience,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return _app_to_response(app)


@router.get("/my", response_model=list[ApplicationResponse])
async def my_applications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    apps = await get_user_applications(db, current_user.id)
    return [_app_to_response(a) for a in apps]


@router.delete("/{app_id}")
async def withdraw(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        await withdraw_application(db, app_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "报名已撤销"}


@router.get("/club/{club_id}", response_model=ApplicationListResponse)
async def club_applications(
    club_id: int,
    status_filter: str | None = Query(None, alias="status"),
    current_user: User = Depends(require_role(["organizer", "admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    # 组织者只能查看自己社团的报名
    if current_user.role == "organizer":
        from sqlalchemy import select
        result = await db.execute(select(Club).where(Club.id == club_id))
        club = result.scalar_one_or_none()
        if not club or club.organizer_id != current_user.id:
            raise HTTPException(status_code=403, detail="你只能查看自己社团的报名")

    apps, total = await get_club_applications(db, club_id, status_filter)
    return ApplicationListResponse(
        items=[_app_to_response(a) for a in apps],
        total=total,
    )


@router.get("/{app_id}", response_model=ApplicationResponse)
async def get_application(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    app = await get_application_by_id(db, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="申请不存在")

    # 权限检查：本人或对应社团组织者或管理员
    if current_user.role == "student" and app.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="权限不足")
    if current_user.role == "organizer":
        from sqlalchemy import select
        result = await db.execute(select(Club).where(Club.id == app.club_id))
        club = result.scalar_one_or_none()
        if not club or club.organizer_id != current_user.id:
            raise HTTPException(status_code=403, detail="权限不足")

    return _app_to_response(app)


@router.put("/{app_id}/review", response_model=ApplicationResponse)
async def review(
    app_id: int,
    data: ApplicationReview,
    current_user: User = Depends(require_role(["organizer", "admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    if data.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="状态只能是 approved 或 rejected")
    try:
        app = await review_application(db, app_id, data.status, data.reject_reason)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return _app_to_response(app)


@router.put("/{app_id}/interview", response_model=ApplicationResponse)
async def interview(
    app_id: int,
    data: InterviewNotify,
    current_user: User = Depends(require_role(["organizer", "admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    try:
        app = await send_interview_notification(
            db, app_id, data.interview_time, data.interview_location, data.interview_notes
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return _app_to_response(app)


@router.put("/{app_id}/admit", response_model=ApplicationResponse)
async def admit(
    app_id: int,
    data: AdmissionDecision,
    current_user: User = Depends(require_role(["organizer", "admin", "super_admin"])),
    db: AsyncSession = Depends(get_db),
):
    if data.status not in ("accepted", "not_accepted"):
        raise HTTPException(status_code=400, detail="状态只能是 accepted 或 not_accepted")
    try:
        app = await make_admission_decision(db, app_id, data.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return _app_to_response(app)


def _app_to_response(app) -> ApplicationResponse:
    return ApplicationResponse(
        id=app.id,
        user_id=app.user_id,
        club_id=app.club_id,
        status=app.status,
        self_intro=app.self_intro,
        reason=app.reason,
        experience=app.experience,
        reject_reason=app.reject_reason,
        interview_time=app.interview_time,
        interview_location=app.interview_location,
        interview_notes=app.interview_notes,
        created_at=app.created_at,
        updated_at=app.updated_at,
        user_name=getattr(app, "user_name", None),
        user_student_id=getattr(app, "user_student_id", None),
        user_college=getattr(app, "user_college", None),
        club_name=getattr(app, "club_name", None),
    )
