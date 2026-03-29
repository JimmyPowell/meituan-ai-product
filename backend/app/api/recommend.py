from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.recommend import RecommendResponse, RecommendItem
from app.services.recommend_service import get_recommendation, get_recommendation_stream
from app.api.deps import get_current_user

router = APIRouter(prefix="/api/recommend", tags=["AI推荐"])


@router.post("", response_model=RecommendResponse)
async def recommend(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """非流式推荐：返回完整 JSON 结果（含 AI 总结文本）"""
    try:
        result, cached = await get_recommendation(db, current_user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 推荐服务异常：{str(e)}")

    # result 可能是新格式 {summary, recommendations} 或旧格式 [...]
    if isinstance(result, dict):
        summary = result.get("summary", "")
        items = result.get("recommendations", [])
    else:
        summary = ""
        items = result

    recommendations = []
    for item in items:
        recommendations.append(RecommendItem(
            club_id=item.get("club_id", 0),
            club_name=item.get("club_name", ""),
            match_score=item.get("match_score", 0),
            reason=item.get("reason", ""),
            tags=item.get("tags", []),
        ))

    return RecommendResponse(summary=summary, recommendations=recommendations, cached=cached)


@router.post("/stream")
async def recommend_stream(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """流式推荐：SSE 方式逐字输出 LLM 响应"""
    try:
        from sqlalchemy import select
        from app.models.user_tag import UserTag
        tag_result = await db.execute(select(UserTag.tag).where(UserTag.user_id == current_user.id))
        user_tags = [row[0] for row in tag_result.all()]
        if not user_tags and not current_user.bio:
            raise ValueError("请先设置兴趣标签或填写自我描述，以便 AI 为你推荐")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    async def event_generator():
        try:
            async for msg_type, content in get_recommendation_stream(db, current_user):
                if msg_type == "text":
                    # 流式文本：逐字推送 summary
                    yield f"data: {content}\n\n"
                elif msg_type == "json":
                    # 结构化数据：一次性推送 JSON 推荐结果
                    yield f"data: [RESULT]{content}\n\n"
            yield "data: [DONE]\n\n"
        except ValueError as e:
            yield f"data: [ERROR] {str(e)}\n\n"
        except Exception as e:
            yield f"data: [ERROR] AI 推荐服务异常：{str(e)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
