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

# 非流式：使用 structured output 强制 JSON
SYSTEM_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签和自我描述，从给定的社团列表中推荐最匹配的5个社团。

要求：
1. 按 match_score 降序排列
2. reason 要具体说明为什么匹配，结合学生的兴趣和社团特点（2-3句话）
3. 如果招新中的社团不足5个，就推荐所有可推荐的社团
4. summary 是一段面向学生的整体推荐总结（3-5句话），用第二人称"你"，语气亲切自然"""

# 流式第一步：只输出自然语言总结
STREAM_SUMMARY_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签、自我描述和可选社团列表，用3-5句话向学生推荐适合的社团方向。

要求：
- 用第二人称"你"，语气亲切自然
- 提及2-3个你认为最匹配的社团名称
- 简要说明为什么这些社团适合该学生
- 不要输出 JSON、列表或结构化数据，只输出自然语言段落"""

USER_PROMPT_TEMPLATE = """## 学生画像
- 兴趣标签：{user_tags}
- 自我描述：{user_bio}

## 可选社团列表
{clubs_json}

请推荐最匹配的社团。"""

# 非流式 response_format JSON Schema
RECOMMEND_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "club_recommendations",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "面向学生的整体推荐总结，3-5句话，语气亲切"
                },
                "recommendations": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "club_id": {"type": "integer"},
                            "club_name": {"type": "string"},
                            "match_score": {"type": "integer"},
                            "reason": {"type": "string"},
                            "tags": {"type": "array", "items": {"type": "string"}},
                        },
                        "required": ["club_id", "club_name", "match_score", "reason", "tags"],
                        "additionalProperties": False,
                    },
                },
            },
            "required": ["summary", "recommendations"],
            "additionalProperties": False,
        },
    },
}


def _compute_hash(tags: list[str], bio: str | None) -> str:
    raw = json.dumps(sorted(tags), ensure_ascii=False) + (bio or "")
    return hashlib.sha256(raw.encode()).hexdigest()


async def _get_user_context(db: AsyncSession, user: User):
    """获取用户标签和社团数据（共用逻辑）"""
    tag_result = await db.execute(select(UserTag.tag).where(UserTag.user_id == user.id))
    user_tags = [row[0] for row in tag_result.all()]

    if not user_tags and not user.bio:
        raise ValueError("请先设置兴趣标签或填写自我描述，以便 AI 为你推荐")

    clubs = await get_all_recruiting_clubs(db)
    if not clubs:
        raise ValueError("当前没有正在招新的社团")

    clubs_data = []
    for club in clubs:
        clubs_data.append({
            "id": club.id,
            "name": club.name,
            "category": club.category,
            "tags": [t.tag for t in club.tags],
            "summary": club.summary,
        })

    user_prompt = USER_PROMPT_TEMPLATE.format(
        user_tags="、".join(user_tags) if user_tags else "未设置",
        user_bio=user.bio or "未填写",
        clubs_json=json.dumps(clubs_data, ensure_ascii=False, indent=2),
    )

    return user_tags, user_prompt


async def get_recommendation(db: AsyncSession, user: User) -> tuple[dict, bool]:
    """非流式推荐，使用 structured output 强制 JSON"""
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
        cache_age = datetime.now(timezone.utc) - cache.created_at.replace(tzinfo=timezone.utc)
        if cache.user_tags_hash == current_hash and cache_age < timedelta(hours=24):
            return json.loads(cache.result_json), True

    user_tags, user_prompt = await _get_user_context(db, user)

    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    response = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=2000,
        response_format=RECOMMEND_SCHEMA,
    )

    content = response.choices[0].message.content.strip()
    result = json.loads(content)

    # 写入缓存
    current_hash = _compute_hash(user_tags, user.bio)
    if cache:
        cache.result_json = json.dumps(result, ensure_ascii=False)
        cache.user_tags_hash = current_hash
        cache.created_at = datetime.now(timezone.utc)
    else:
        db.add(RecommendCache(
            user_id=user.id,
            result_json=json.dumps(result, ensure_ascii=False),
            user_tags_hash=current_hash,
        ))

    await db.commit()
    return result, False


async def get_recommendation_stream(db: AsyncSession, user: User):
    """流式推荐：两步走
    1. 流式输出自然语言 summary（用户可见）
    2. 非流式调用 structured output 获取 JSON 推荐（用户不可见，最后一次性返回）
    """
    user_tags_list, user_prompt = await _get_user_context(db, user)

    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)

    # 第一步：流式输出 summary
    stream = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": STREAM_SUMMARY_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=500,
        stream=True,
    )

    summary_text = ""
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            delta = chunk.choices[0].delta.content
            summary_text += delta
            yield ("text", delta)

    # 第二步：非流式获取结构化 JSON 推荐
    response = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=2000,
        response_format=RECOMMEND_SCHEMA,
    )

    content = response.choices[0].message.content.strip()
    result = json.loads(content)
    recommendations = result.get("recommendations", [])

    # 发送结构化结果
    yield ("json", json.dumps(recommendations, ensure_ascii=False))

    # 写缓存
    try:
        tag_result = await db.execute(select(UserTag.tag).where(UserTag.user_id == user.id))
        user_tags = [row[0] for row in tag_result.all()]
        current_hash = _compute_hash(user_tags, user.bio)
        cache_data = {"summary": summary_text.strip(), "recommendations": recommendations}

        cache_result = await db.execute(
            select(RecommendCache).where(RecommendCache.user_id == user.id)
        )
        cache = cache_result.scalar_one_or_none()
        if cache:
            cache.result_json = json.dumps(cache_data, ensure_ascii=False)
            cache.user_tags_hash = current_hash
            cache.created_at = datetime.now(timezone.utc)
        else:
            db.add(RecommendCache(
                user_id=user.id,
                result_json=json.dumps(cache_data, ensure_ascii=False),
                user_tags_hash=current_hash,
            ))
        await db.commit()
    except Exception:
        pass


async def clear_user_cache(db: AsyncSession, user_id: int):
    """清除用户推荐缓存（用户修改标签/bio 时调用）"""
    await db.execute(delete(RecommendCache).where(RecommendCache.user_id == user_id))
    await db.commit()
