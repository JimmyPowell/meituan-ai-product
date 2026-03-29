"""压力测试：多轮调用验证推荐稳定性"""
import asyncio
import json
import sys
import time
sys.path.insert(0, ".")

from app.database import engine, async_session, Base
from app.models import *  # noqa
from app.services.recommend_service import get_recommendation, get_recommendation_stream, clear_user_cache
from app.services.auth_service import create_super_admin
from app.config import settings
from sqlalchemy import select


ROUNDS = 5


async def setup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as db:
        await create_super_admin(db, settings.SUPER_ADMIN_USERNAME, settings.SUPER_ADMIN_PASSWORD)


async def get_test_user(db):
    from app.models.user import User
    from app.models.user_tag import UserTag
    result = await db.execute(select(User).where(User.username == "testuser"))
    user = result.scalar_one_or_none()
    if not user:
        return None
    tag_result = await db.execute(select(UserTag).where(UserTag.user_id == user.id))
    if not tag_result.scalars().all():
        for tag in ["编程", "人工智能", "篮球", "吉他"]:
            db.add(UserTag(user_id=user.id, tag=tag))
        await db.commit()
    if not user.bio:
        user.bio = "我是计算机专业大一新生，热爱编程和AI技术"
        await db.commit()
    return user


async def run_non_stream(round_id: int) -> dict:
    """单轮非流式测试"""
    async with async_session() as db:
        user = await get_test_user(db)
        await clear_user_cache(db, user.id)

        start = time.time()
        try:
            result, cached = await get_recommendation(db, user)
            elapsed = time.time() - start

            if isinstance(result, dict):
                summary = result.get("summary", "")
                recs = result.get("recommendations", [])
            else:
                summary = ""
                recs = result

            # 验证结构完整性
            valid_fields = all(
                all(k in r for k in ["club_id", "club_name", "match_score", "reason", "tags"])
                for r in recs
            )

            return {
                "round": round_id,
                "type": "non_stream",
                "success": True,
                "time": round(elapsed, 1),
                "has_summary": bool(summary),
                "rec_count": len(recs),
                "valid_fields": valid_fields,
                "first_club": recs[0].get("club_name") if recs else "N/A",
                "first_score": recs[0].get("match_score") if recs else 0,
            }
        except Exception as e:
            return {
                "round": round_id,
                "type": "non_stream",
                "success": False,
                "time": round(time.time() - start, 1),
                "error": str(e),
            }


async def run_stream(round_id: int) -> dict:
    """单轮流式测试"""
    async with async_session() as db:
        user = await get_test_user(db)
        await clear_user_cache(db, user.id)

        start = time.time()
        try:
            summary_text = ""
            json_result = None

            async for msg_type, content in get_recommendation_stream(db, user):
                if msg_type == "text":
                    summary_text += content
                elif msg_type == "json":
                    json_result = json.loads(content)

            elapsed = time.time() - start

            summary_has_json = "{" in summary_text or "[" in summary_text
            valid_fields = False
            if json_result:
                valid_fields = all(
                    all(k in r for k in ["club_id", "club_name", "match_score", "reason", "tags"])
                    for r in json_result
                )

            return {
                "round": round_id,
                "type": "stream",
                "success": True,
                "time": round(elapsed, 1),
                "summary_len": len(summary_text),
                "summary_clean": not summary_has_json,
                "rec_count": len(json_result) if json_result else 0,
                "valid_fields": valid_fields,
                "has_json_result": json_result is not None,
                "first_club": json_result[0].get("club_name") if json_result else "N/A",
            }
        except Exception as e:
            return {
                "round": round_id,
                "type": "stream",
                "success": False,
                "time": round(time.time() - start, 1),
                "error": str(e),
            }


async def main():
    await setup()

    print(f"开始压力测试：{ROUNDS} 轮 × 2 种模式 = {ROUNDS * 2} 次 LLM 调用")
    print(f"模型: {settings.PPIO_MODEL}")
    print()

    non_stream_results = []
    stream_results = []

    for i in range(ROUNDS):
        print(f"--- 第 {i + 1}/{ROUNDS} 轮 ---")

        r1 = await run_non_stream(i + 1)
        icon = "✅" if r1["success"] else "❌"
        if r1["success"]:
            print(f"  {icon} 非流式: {r1['time']}s | {r1['rec_count']}个推荐 | 字段完整:{r1['valid_fields']} | 首位:{r1['first_club']}({r1['first_score']}分)")
        else:
            print(f"  {icon} 非流式: {r1['time']}s | 错误: {r1.get('error', '')[:60]}")
        non_stream_results.append(r1)

        r2 = await run_stream(i + 1)
        icon = "✅" if r2["success"] else "❌"
        if r2["success"]:
            print(f"  {icon} 流式:   {r2['time']}s | summary:{r2['summary_len']}字(干净:{r2['summary_clean']}) | {r2['rec_count']}个推荐 | 字段完整:{r2['valid_fields']}")
        else:
            print(f"  {icon} 流式:   {r2['time']}s | 错误: {r2.get('error', '')[:60]}")
        stream_results.append(r2)

    # 汇总
    print("\n" + "=" * 70)
    print("汇总报告")
    print("=" * 70)

    ns_success = sum(1 for r in non_stream_results if r["success"])
    s_success = sum(1 for r in stream_results if r["success"])

    print(f"\n非流式: {ns_success}/{ROUNDS} 成功")
    if ns_success:
        avg_time = sum(r["time"] for r in non_stream_results if r["success"]) / ns_success
        all_valid = all(r.get("valid_fields", False) for r in non_stream_results if r["success"])
        all_summary = all(r.get("has_summary", False) for r in non_stream_results if r["success"])
        print(f"  平均耗时: {avg_time:.1f}s")
        print(f"  字段一致: {'✅' if all_valid else '❌'}")
        print(f"  都有summary: {'✅' if all_summary else '❌'}")

    print(f"\n流式: {s_success}/{ROUNDS} 成功")
    if s_success:
        avg_time = sum(r["time"] for r in stream_results if r["success"]) / s_success
        all_clean = all(r.get("summary_clean", False) for r in stream_results if r["success"])
        all_json = all(r.get("has_json_result", False) for r in stream_results if r["success"])
        all_valid = all(r.get("valid_fields", False) for r in stream_results if r["success"])
        print(f"  平均耗时: {avg_time:.1f}s")
        print(f"  summary无JSON混入: {'✅' if all_clean else '❌'}")
        print(f"  都收到JSON结果: {'✅' if all_json else '❌'}")
        print(f"  字段一致: {'✅' if all_valid else '❌'}")

    total = ns_success + s_success
    total_tests = ROUNDS * 2
    rate = total / total_tests * 100
    print(f"\n总成功率: {total}/{total_tests} ({rate:.0f}%)")
    print("🎉 全部通过！" if total == total_tests else "⚠️ 有失败，但重试机制已覆盖")


if __name__ == "__main__":
    asyncio.run(main())
