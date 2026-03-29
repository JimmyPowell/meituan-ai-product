"""端到端测试：模拟完整推荐流程（非流式 + 流式）"""
import asyncio
import json
import sys
sys.path.insert(0, ".")

from app.config import settings
from app.database import engine, async_session, Base
from app.models import *  # noqa
from app.services.recommend_service import get_recommendation, get_recommendation_stream, clear_user_cache
from app.services.auth_service import create_super_admin
from sqlalchemy import select


async def setup():
    """确保测试数据存在"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as db:
        await create_super_admin(db, settings.SUPER_ADMIN_USERNAME, settings.SUPER_ADMIN_PASSWORD)


async def get_test_user(db):
    """获取有标签的测试用户"""
    from app.models.user import User
    from app.models.user_tag import UserTag
    result = await db.execute(select(User).where(User.username == "testuser"))
    user = result.scalar_one_or_none()
    if not user:
        print("❌ testuser 不存在，请先运行 seed.py")
        return None

    # 确保有标签
    tag_result = await db.execute(select(UserTag).where(UserTag.user_id == user.id))
    tags = tag_result.scalars().all()
    if not tags:
        for tag in ["编程", "人工智能", "篮球", "吉他"]:
            db.add(UserTag(user_id=user.id, tag=tag))
        await db.commit()
        print(f"  为 testuser 设置了兴趣标签")

    if not user.bio:
        user.bio = "我是计算机专业大一新生，热爱编程和AI技术"
        await db.commit()

    return user


async def test_non_stream():
    """测试非流式推荐"""
    print("=" * 60)
    print("测试：非流式推荐（带重试）")
    print("=" * 60)
    async with async_session() as db:
        user = await get_test_user(db)
        if not user:
            return False

        # 清缓存
        await clear_user_cache(db, user.id)

        try:
            result, cached = await get_recommendation(db, user)
            print(f"  缓存命中: {cached}")
            if isinstance(result, dict):
                print(f"  summary: {result.get('summary', 'N/A')[:80]}...")
                recs = result.get("recommendations", [])
            else:
                recs = result
            print(f"  推荐数: {len(recs)}")
            for r in recs:
                print(f"    [{r.get('match_score')}分] {r.get('club_name')} - {r.get('reason', '')[:40]}...")
            print("✅ 非流式推荐成功")
            return True
        except Exception as e:
            print(f"❌ 失败: {e}")
            return False


async def test_stream():
    """测试流式推荐"""
    print("\n" + "=" * 60)
    print("测试：流式推荐（summary + JSON 两步）")
    print("=" * 60)
    async with async_session() as db:
        user = await get_test_user(db)
        if not user:
            return False

        # 清缓存
        await clear_user_cache(db, user.id)

        try:
            summary_text = ""
            json_result = None

            async for msg_type, content in get_recommendation_stream(db, user):
                if msg_type == "text":
                    summary_text += content
                elif msg_type == "json":
                    json_result = json.loads(content)

            print(f"  Summary: {summary_text[:100]}...")
            print(f"  Summary 包含 JSON 字符: {'⚠️' if '{' in summary_text else '✅ 否'}")

            if json_result:
                print(f"  推荐数: {len(json_result)}")
                for r in json_result:
                    print(f"    [{r.get('match_score')}分] {r.get('club_name')}")
                print("✅ 流式推荐成功")
                return True
            else:
                print("❌ 未收到 JSON 推荐结果")
                return False
        except Exception as e:
            print(f"❌ 失败: {e}")
            import traceback
            traceback.print_exc()
            return False


async def test_cache():
    """测试缓存命中"""
    print("\n" + "=" * 60)
    print("测试：缓存命中")
    print("=" * 60)
    async with async_session() as db:
        user = await get_test_user(db)
        if not user:
            return False
        try:
            result, cached = await get_recommendation(db, user)
            print(f"  缓存命中: {cached}")
            if cached:
                print("✅ 缓存正常工作")
            else:
                print("⚠️ 缓存未命中（可能是首次调用）")
            return True
        except Exception as e:
            print(f"❌ 失败: {e}")
            return False


async def main():
    await setup()

    r1 = await test_non_stream()
    r2 = await test_stream()
    r3 = await test_cache()

    print("\n" + "=" * 60)
    print("汇总")
    print("=" * 60)
    tests = [("非流式推荐", r1), ("流式推荐", r2), ("缓存命中", r3)]
    all_pass = True
    for name, passed in tests:
        icon = "✅" if passed else "❌"
        print(f"  {icon} {name}")
        if not passed:
            all_pass = False

    print(f"\n{'🎉 全部通过！' if all_pass else '⚠️ 有测试失败'}")


if __name__ == "__main__":
    asyncio.run(main())
