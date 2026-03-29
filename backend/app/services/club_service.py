from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.club import Club, ClubTag


async def get_clubs(
    db: AsyncSession,
    category: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    tag: str | None = None,
    page: int = 1,
    page_size: int = 12,
) -> tuple[list[Club], int]:
    query = select(Club).options(selectinload(Club.tags))
    count_query = select(func.count()).select_from(Club)

    # 筛选条件
    if category:
        query = query.where(Club.category == category)
        count_query = count_query.where(Club.category == category)
    if status:
        query = query.where(Club.recruitment_status == status)
        count_query = count_query.where(Club.recruitment_status == status)
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.where(Club.name.ilike(like_pattern) | Club.summary.ilike(like_pattern))
        count_query = count_query.where(Club.name.ilike(like_pattern) | Club.summary.ilike(like_pattern))
    if tag:
        query = query.join(ClubTag).where(ClubTag.tag == tag)
        count_query = count_query.join(ClubTag).where(ClubTag.tag == tag)

    # 总数
    total = (await db.execute(count_query)).scalar()

    # 分页
    offset = (page - 1) * page_size
    result = await db.execute(
        query.order_by(Club.created_at.desc()).offset(offset).limit(page_size)
    )
    items = list(result.scalars().unique().all())
    return items, total


async def get_club_by_id(db: AsyncSession, club_id: int) -> Club | None:
    result = await db.execute(
        select(Club).options(selectinload(Club.tags)).where(Club.id == club_id)
    )
    return result.scalar_one_or_none()


async def create_club(db: AsyncSession, **kwargs) -> Club:
    tags = kwargs.pop("tags", [])
    club = Club(**kwargs)
    db.add(club)
    await db.flush()

    for tag_name in tags:
        db.add(ClubTag(club_id=club.id, tag=tag_name))

    await db.commit()
    await db.refresh(club)
    # 重新加载 tags
    return await get_club_by_id(db, club.id)


async def update_club(db: AsyncSession, club: Club, **kwargs) -> Club:
    tags = kwargs.pop("tags", None)
    for key, value in kwargs.items():
        if value is not None:
            setattr(club, key, value)

    if tags is not None:
        # 删除旧标签
        for old_tag in club.tags:
            await db.delete(old_tag)
        await db.flush()
        # 添加新标签
        for tag_name in tags:
            db.add(ClubTag(club_id=club.id, tag=tag_name))

    await db.commit()
    return await get_club_by_id(db, club.id)


async def delete_club(db: AsyncSession, club: Club):
    await db.delete(club)
    await db.commit()


async def get_all_recruiting_clubs(db: AsyncSession) -> list[Club]:
    """获取所有招新中的社团（用于 AI 推荐）"""
    result = await db.execute(
        select(Club)
        .options(selectinload(Club.tags))
        .where(Club.recruitment_status == "open")
    )
    return list(result.scalars().unique().all())
