import hashlib
import json
from datetime import datetime, timedelta, timezone

from openai import AsyncOpenAI
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.recommend import RecommendCache
from app.models.user import User
from app.models.user_tag import UserTag
from app.services.club_service import get_all_recruiting_clubs

SYSTEM_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签和自我描述，从给定的社团列表中推荐最匹配的5个社团。

输出要求：
1. 严格按 JSON 数组格式输出，不要包含其他内容
2. 每个推荐包含：club_id(int)、club_name(str)、match_score(0-100的int)、reason(str, 2-3句话)、tags(list[str])
3. 按 match_score 降序排列
4. reason 要具体说明为什么匹配，结合学生的兴趣和社团特点
5. 如果招新中的社团不足5个，就推荐所有可推荐的社团"""

USER_PROMPT_TEMPLATE = """## 学生画像
- 兴趣标签：{user_tags}
- 自我描述：{user_bio}

## 可选社团列表
{clubs_json}

请推荐最匹配的社团（最多5个），以 JSON 数组格式输出：
[{{"club_id": 1, "club_name": "社团名", "match_score": 95, "reason": "推荐理由", "tags": ["标签1"]}}]"""


def _compute_hash(tags: list[str], bio: str | None) -> str:
    raw = json.dumps(sorted(tags), ensure_ascii=False) + (bio or "")
    return hashlib.sha256(raw.encode()).hexdigest()


async def get_recommendation(db: AsyncSession, user: User) -> tuple[list[dict], bool]:
    # 获取用户标签
    tag_result = await db.execute(select(UserTag.tag).where(UserTag.user_id == user.id))
    user_tags = [row[0] for row in tag_result.all()]

    if not user_tags and not user.bio:
        raise ValueError("请先设置兴趣标签或填写自我描述，以便 AI 为你推荐")

    # 检查缓存
    current_hash = _compute_hash(user_tags, user.bio)
    cache_result = await db.execute(
        select(RecommendCache).where(RecommendCache.user_id == user.id)
    )
    cache = cache_result.scalar_one_or_none()

    if cache:
        # 检查哈希和时间
        cache_age = datetime.now(timezone.utc) - cache.created_at.replace(tzinfo=timezone.utc)
        if cache.user_tags_hash == current_hash and cache_age < timedelta(hours=24):
            return json.loads(cache.result_json), True

    # 获取招新中社团
    clubs = await get_all_recruiting_clubs(db)
    if not clubs:
        raise ValueError("当前没有正在招新的社团")

    # 构建社团摘要
    clubs_data = []
    for club in clubs:
        clubs_data.append({
            "id": club.id,
            "name": club.name,
            "category": club.category,
            "tags": [t.tag for t in club.tags],
            "summary": club.summary,
        })

    # 调用 LLM
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    user_prompt = USER_PROMPT_TEMPLATE.format(
        user_tags="、".join(user_tags) if user_tags else "未设置",
        user_bio=user.bio or "未填写",
        clubs_json=json.dumps(clubs_data, ensure_ascii=False, indent=2),
    )

    response = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=2000,
    )

    # 解析结果
    content = response.choices[0].message.content.strip()
    # 提取 JSON（处理可能的 markdown 包裹）
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1])

    recommendations = json.loads(content)

    # 写入缓存
    if cache:
        cache.result_json = json.dumps(recommendations, ensure_ascii=False)
        cache.user_tags_hash = current_hash
        cache.created_at = datetime.now(timezone.utc)
    else:
        db.add(RecommendCache(
            user_id=user.id,
            result_json=json.dumps(recommendations, ensure_ascii=False),
            user_tags_hash=current_hash,
        ))

    await db.commit()
    return recommendations, False


async def get_recommendation_stream(db: AsyncSession, user: User):
    """流式 AI 推荐，返回 AsyncGenerator[str, None]"""
    # 获取用户标签
    tag_result = await db.execute(select(UserTag.tag).where(UserTag.user_id == user.id))
    user_tags = [row[0] for row in tag_result.all()]

    if not user_tags and not user.bio:
        raise ValueError("请先设置兴趣标签或填写自我描述，以便 AI 为你推荐")

    # 获取招新中社团
    clubs = await get_all_recruiting_clubs(db)
    if not clubs:
        raise ValueError("当前没有正在招新的社团")

    # 构建社团摘要
    clubs_data = []
    for club in clubs:
        clubs_data.append({
            "id": club.id,
            "name": club.name,
            "category": club.category,
            "tags": [t.tag for t in club.tags],
            "summary": club.summary,
        })

    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    user_prompt = USER_PROMPT_TEMPLATE.format(
        user_tags="、".join(user_tags) if user_tags else "未设置",
        user_bio=user.bio or "未填写",
        clubs_json=json.dumps(clubs_data, ensure_ascii=False, indent=2),
    )

    stream = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=2000,
        stream=True,
    )

    full_content = ""
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            delta = chunk.choices[0].delta.content
            full_content += delta
            yield delta

    # 流式完成后写缓存
    try:
        content = full_content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1])
        recommendations = json.loads(content)

        current_hash = _compute_hash(user_tags, user.bio)
        cache_result = await db.execute(
            select(RecommendCache).where(RecommendCache.user_id == user.id)
        )
        cache = cache_result.scalar_one_or_none()
        if cache:
            cache.result_json = json.dumps(recommendations, ensure_ascii=False)
            cache.user_tags_hash = current_hash
            cache.created_at = datetime.now(timezone.utc)
        else:
            db.add(RecommendCache(
                user_id=user.id,
                result_json=json.dumps(recommendations, ensure_ascii=False),
                user_tags_hash=current_hash,
            ))
        await db.commit()
    except (json.JSONDecodeError, Exception):
        pass  # 缓存写入失败不影响流式输出


async def clear_user_cache(db: AsyncSession, user_id: int):
    """清除用户推荐缓存（用户修改标签/bio 时调用）"""
    await db.execute(delete(RecommendCache).where(RecommendCache.user_id == user_id))
    await db.commit()
