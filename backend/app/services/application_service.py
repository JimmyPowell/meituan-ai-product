from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.application import Application
from app.models.user import User
from app.models.club import Club
from app.services.notification_service import create_notification


async def create_application(
    db: AsyncSession,
    user_id: int,
    club_id: int,
    self_intro: str,
    reason: str,
    experience: str | None = None,
) -> Application:
    # 检查是否已报名
    result = await db.execute(
        select(Application).where(
            Application.user_id == user_id, Application.club_id == club_id
        )
    )
    if result.scalar_one_or_none():
        raise ValueError("你已经报名过该社团")

    # 检查社团是否在招新
    club_result = await db.execute(select(Club).where(Club.id == club_id))
    club = club_result.scalar_one_or_none()
    if not club:
        raise ValueError("社团不存在")
    if club.recruitment_status != "open":
        raise ValueError("该社团当前未开放招新")

    application = Application(
        user_id=user_id,
        club_id=club_id,
        self_intro=self_intro,
        reason=reason,
        experience=experience,
        status="pending",
    )
    db.add(application)
    await db.commit()
    await db.refresh(application)

    # 通知新生：报名提交成功
    await create_notification(
        db, user_id,
        title="报名提交成功",
        content=f"你已成功报名「{club.name}」，请耐心等待审核结果。",
        type="application_submitted",
        related_id=application.id,
    )

    # 通知社团组织者：有新报名
    if club.organizer_id:
        user_result = await db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one()
        await create_notification(
            db, club.organizer_id,
            title="新的报名申请",
            content=f"学生「{user.name}」报名了「{club.name}」，请及时审核。",
            type="new_application",
            related_id=application.id,
        )

    return application


async def withdraw_application(db: AsyncSession, app_id: int, user_id: int) -> Application:
    """撤销报名（仅 pending 状态可撤销）"""
    result = await db.execute(
        select(Application).where(Application.id == app_id, Application.user_id == user_id)
    )
    application = result.scalar_one_or_none()
    if not application:
        raise ValueError("申请不存在")
    if application.status != "pending":
        raise ValueError("只有待审核状态的申请可以撤销")

    # 获取社团名
    club_result = await db.execute(select(Club.name).where(Club.id == application.club_id))
    club_name = club_result.scalar_one()

    await db.delete(application)
    await db.commit()

    # 通知组织者
    club_result2 = await db.execute(select(Club).where(Club.id == application.club_id))
    club = club_result2.scalar_one_or_none()
    if club and club.organizer_id:
        user_result = await db.execute(select(User.name).where(User.id == user_id))
        user_name = user_result.scalar_one()
        await create_notification(
            db, club.organizer_id,
            title="报名已撤销",
            content=f"学生「{user_name}」撤销了对「{club_name}」的报名申请。",
            type="application_withdrawn",
        )

    return application


async def get_user_applications(
    db: AsyncSession, user_id: int
) -> list[Application]:
    result = await db.execute(
        select(Application)
        .where(Application.user_id == user_id)
        .order_by(Application.created_at.desc())
    )
    apps = list(result.scalars().all())
    # 补充社团名称
    for app in apps:
        club_result = await db.execute(select(Club.name).where(Club.id == app.club_id))
        app.club_name = club_result.scalar_one_or_none()
    return apps


async def get_club_applications(
    db: AsyncSession, club_id: int, status_filter: str | None = None
) -> tuple[list[Application], int]:
    query = select(Application).where(Application.club_id == club_id)
    count_query = select(func.count()).select_from(Application).where(Application.club_id == club_id)

    if status_filter:
        query = query.where(Application.status == status_filter)
        count_query = count_query.where(Application.status == status_filter)

    total = (await db.execute(count_query)).scalar()
    result = await db.execute(query.order_by(Application.created_at.desc()))
    apps = list(result.scalars().all())

    # 补充用户信息
    for app in apps:
        user_result = await db.execute(
            select(User.name, User.student_id, User.college).where(User.id == app.user_id)
        )
        row = user_result.one_or_none()
        if row:
            app.user_name = row[0]
            app.user_student_id = row[1]
            app.user_college = row[2]

    return apps, total


async def get_application_by_id(db: AsyncSession, app_id: int) -> Application | None:
    result = await db.execute(select(Application).where(Application.id == app_id))
    app = result.scalar_one_or_none()
    if app:
        # 补充关联信息
        user_result = await db.execute(
            select(User.name, User.student_id, User.college).where(User.id == app.user_id)
        )
        row = user_result.one_or_none()
        if row:
            app.user_name = row[0]
            app.user_student_id = row[1]
            app.user_college = row[2]
        club_result = await db.execute(select(Club.name).where(Club.id == app.club_id))
        app.club_name = club_result.scalar_one_or_none()
    return app


async def review_application(
    db: AsyncSession, app_id: int, status: str, reject_reason: str | None = None
) -> Application:
    result = await db.execute(select(Application).where(Application.id == app_id))
    application = result.scalar_one_or_none()
    if not application:
        raise ValueError("申请不存在")
    if application.status != "pending":
        raise ValueError("该申请已被审核")

    application.status = status
    if status == "rejected" and reject_reason:
        application.reject_reason = reject_reason

    await db.commit()
    await db.refresh(application)

    # 获取社团名称
    club_result = await db.execute(select(Club.name).where(Club.id == application.club_id))
    club_name = club_result.scalar_one()

    # 通知新生审核结果
    if status == "approved":
        await create_notification(
            db, application.user_id,
            title="报名审核通过",
            content=f"恭喜！你报名的「{club_name}」审核已通过，请等待后续面试通知。",
            type="review_result",
            related_id=application.id,
        )
    elif status == "rejected":
        content = f"很遗憾，你报名的「{club_name}」未通过审核。"
        if reject_reason:
            content += f"原因：{reject_reason}"
        await create_notification(
            db, application.user_id,
            title="报名审核未通过",
            content=content,
            type="review_result",
            related_id=application.id,
        )

    return application


async def send_interview_notification(
    db: AsyncSession,
    app_id: int,
    interview_time,
    interview_location: str,
    interview_notes: str | None = None,
) -> Application:
    result = await db.execute(select(Application).where(Application.id == app_id))
    application = result.scalar_one_or_none()
    if not application:
        raise ValueError("申请不存在")
    if application.status != "approved":
        raise ValueError("只能对审核通过的申请发送面试通知")

    application.status = "interview_notified"
    application.interview_time = interview_time
    application.interview_location = interview_location
    application.interview_notes = interview_notes
    await db.commit()
    await db.refresh(application)

    # 获取社团名称
    club_result = await db.execute(select(Club.name).where(Club.id == application.club_id))
    club_name = club_result.scalar_one()

    # 通知新生
    content = f"你报名的「{club_name}」邀请你参加面试。\n时间：{interview_time}\n地点：{interview_location}"
    if interview_notes:
        content += f"\n注意事项：{interview_notes}"

    await create_notification(
        db, application.user_id,
        title="面试通知",
        content=content,
        type="interview",
        related_id=application.id,
    )

    return application


async def make_admission_decision(
    db: AsyncSession, app_id: int, status: str
) -> Application:
    result = await db.execute(select(Application).where(Application.id == app_id))
    application = result.scalar_one_or_none()
    if not application:
        raise ValueError("申请不存在")
    if application.status != "interview_notified":
        raise ValueError("只能对已面试的申请做出录取决定")

    application.status = status  # accepted / not_accepted
    await db.commit()
    await db.refresh(application)

    # 获取社团名称
    club_result = await db.execute(select(Club.name).where(Club.id == application.club_id))
    club_name = club_result.scalar_one()

    if status == "accepted":
        await create_notification(
            db, application.user_id,
            title="恭喜录取",
            content=f"恭喜！你已被「{club_name}」正式录取，欢迎加入！",
            type="admission",
            related_id=application.id,
        )
    else:
        await create_notification(
            db, application.user_id,
            title="未被录取",
            content=f"很遗憾，你未被「{club_name}」录取。感谢你的参与，期待下次再见！",
            type="admission",
            related_id=application.id,
        )

    return application
