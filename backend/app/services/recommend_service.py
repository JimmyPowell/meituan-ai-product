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

JSON_SYSTEM_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签和自我描述，从给定的社团列表中推荐最匹配的5个社团。

请以 JSON 格式输出，包含以下字段：
- summary: 面向学生的整体推荐总结（3-5句话，用第二人称"你"，语气亲切自然）
- recommendations: 推荐数组，每个元素包含：
  - club_id: 社团ID（整数）
  - club_name: 社团名称
  - match_score: 匹配度（0-100整数）
  - reason: 推荐理由（2-3句话）
  - tags: 相关标签数组

按 match_score 降序排列，最多5个。"""

SUMMARY_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签、自我描述和可选社团列表，用3-5句话向学生推荐适合的社团方向。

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


def _compute_hash(tags: list[str], bio: str | None) -> str:
    raw = json.dumps(sorted(tags), ensure_ascii=False) + (bio or "")
    return hashlib.sha256(raw.encode()).hexdigest()


async def _get_user_context(db: AsyncSession, user: User):
    """获取用户标签和社团数据"""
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


async def _call_llm_json(client: AsyncOpenAI, user_prompt: str, max_retries: int = 3) -> dict:
    """调用 LLM 获取 JSON 推荐结果，带重试和兜底"""
    last_error = None

    for attempt in range(max_retries):
        try:
            # 优先用 json_object 格式
            response = await client.chat.completions.create(
                model=settings.PPIO_MODEL,
                messages=[
                    {"role": "system", "content": JSON_SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=2000,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content
            if not content or not content.strip():
                last_error = ValueError(f"第{attempt + 1}次调用返回空内容")
                continue

            result = json.loads(content.strip())
            # 验证结构
            if "recommendations" in result and len(result["recommendations"]) > 0:
                return result
            last_error = ValueError(f"第{attempt + 1}次返回缺少 recommendations")
        except json.JSONDecodeError as e:
            last_error = e
            # 尝试清理 markdown 包裹
            if content:
                cleaned = content.strip()
                if cleaned.startswith("```"):
                    lines = cleaned.split("\n")
                    cleaned = "\n".join(lines[1:-1])
                try:
                    return json.loads(cleaned)
                except json.JSONDecodeError:
                    pass
        except Exception as e:
            last_error = e

    # 所有重试失败，最后一次不带 response_format 尝试
    try:
        response = await client.chat.completions.create(
            model=settings.PPIO_MODEL,
            messages=[
                {"role": "system", "content": JSON_SYSTEM_PROMPT + "\n\n严格输出纯JSON，不要用markdown代码块包裹。"},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=2000,
        )
        content = response.choices[0].message.content.strip()
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1])
        return json.loads(content)
    except Exception:
        raise ValueError(f"AI 推荐服务暂时不可用，请稍后再试（{last_error}）")


async def _write_cache(db: AsyncSession, user_id: int, user_bio: str | None, result: dict):
    """写入推荐缓存"""
    tag_result = await db.execute(select(UserTag.tag).where(UserTag.user_id == user_id))
    user_tags = [row[0] for row in tag_result.all()]
    current_hash = _compute_hash(user_tags, user_bio)

    cache_result = await db.execute(
        select(RecommendCache).where(RecommendCache.user_id == user_id)
    )
    cache = cache_result.scalar_one_or_none()
    if cache:
        cache.result_json = json.dumps(result, ensure_ascii=False)
        cache.user_tags_hash = current_hash
        cache.created_at = datetime.now(timezone.utc)
    else:
        db.add(RecommendCache(
            user_id=user_id,
            result_json=json.dumps(result, ensure_ascii=False),
            user_tags_hash=current_hash,
        ))
    await db.commit()


async def get_recommendation(db: AsyncSession, user: User) -> tuple[dict, bool]:
    """非流式推荐"""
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

    _, user_prompt = await _get_user_context(db, user)
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    result = await _call_llm_json(client, user_prompt)

    await _write_cache(db, user.id, user.bio, result)
    return result, False


async def get_recommendation_stream(db: AsyncSession, user: User):
    """流式推荐：第一步流式 summary，第二步非流式 JSON"""
    _, user_prompt = await _get_user_context(db, user)
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)

    # 第一步：流式输出 summary
    stream = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": SUMMARY_PROMPT},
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

    # 第二步：非流式 JSON（带重试）
    result = await _call_llm_json(client, user_prompt)
    recommendations = result.get("recommendations", [])
    yield ("json", json.dumps(recommendations, ensure_ascii=False))

    # 写缓存
    try:
        cache_data = {"summary": summary_text.strip(), "recommendations": recommendations}
        await _write_cache(db, user.id, user.bio, cache_data)
    except Exception:
        pass


async def clear_user_cache(db: AsyncSession, user_id: int):
    """清除用户推荐缓存"""
    await db.execute(delete(RecommendCache).where(RecommendCache.user_id == user_id))
    await db.commit()
