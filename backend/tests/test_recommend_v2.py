"""验证 json_object 方案的字段稳定性（跑3次）"""
import asyncio
import json
import sys
sys.path.insert(0, ".")

from openai import AsyncOpenAI
from app.config import settings

SYSTEM_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签和自我描述，从给定的社团列表中推荐最匹配的5个社团。

请以 JSON 格式输出，包含以下字段：
- summary: 面向学生的整体推荐总结（3-5句话，用第二人称"你"）
- recommendations: 推荐数组，每个元素包含：
  - club_id: 社团ID（整数）
  - club_name: 社团名称
  - match_score: 匹配度（0-100整数）
  - reason: 推荐理由（2-3句话）
  - tags: 相关标签数组

按 match_score 降序排列，最多5个。"""

USER_PROMPT = """## 学生画像
- 兴趣标签：编程、人工智能、篮球、吉他
- 自我描述：我是计算机专业大一新生，热爱编程和AI技术，课余喜欢打篮球和弹吉他

## 可选社团列表
[
  {"id": 1, "name": "计算机协会", "category": "学术科技", "tags": ["编程", "算法", "人工智能"], "summary": "编程竞赛和AI项目实战"},
  {"id": 3, "name": "篮球俱乐部", "category": "体育运动", "tags": ["篮球", "体育竞技"], "summary": "专业训练和校际比赛"},
  {"id": 8, "name": "吉他社", "category": "文化艺术", "tags": ["吉他", "音乐", "乐队"], "summary": "吉他教学和校园弹唱会"},
  {"id": 7, "name": "创业俱乐部", "category": "创新创业", "tags": ["创业", "商业"], "summary": "创业资源和项目孵化"},
  {"id": 12, "name": "机器人实验室", "category": "学术科技", "tags": ["机器人", "硬件"], "summary": "RoboMaster赛事"}
]

请推荐最匹配的社团。"""

SIMPLE_JSON_FORMAT = {"type": "json_object"}


async def run_once(run_id: int):
    print(f"\n--- 第 {run_id} 次调用 ---")
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    response = await client.chat.completions.create(
        model=settings.PPIO_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT},
        ],
        temperature=0.7,
        max_tokens=2000,
        response_format=SIMPLE_JSON_FORMAT,
    )
    content = response.choices[0].message.content.strip()
    result = json.loads(content)

    # 检查字段
    has_summary = "summary" in result
    recs = result.get("recommendations", [])
    if recs:
        r0 = recs[0]
        fields = list(r0.keys())
        has_club_id = "club_id" in r0
        has_id = "id" in r0
        score_key = "match_score" if "match_score" in r0 else ("score" if "score" in r0 else "???")
        print(f"  summary: {'✅' if has_summary else '❌'} ({result.get('summary','')[:60]}...)")
        print(f"  推荐数: {len(recs)}")
        print(f"  字段名: {fields}")
        print(f"  club_id: {'✅' if has_club_id else '❌ (用了 ' + ('id' if has_id else '???') + ')'}")
        print(f"  score_key: {score_key}")
        print(f"  第一条: {r0.get('club_name') or r0.get('name')} = {r0.get('match_score') or r0.get('score')}")
    return result


async def main():
    results = []
    for i in range(3):
        try:
            r = await run_once(i + 1)
            results.append(r)
        except Exception as e:
            print(f"  ❌ 失败: {e}")

    # 分析字段一致性
    print("\n=== 字段一致性分析 ===")
    for i, r in enumerate(results):
        recs = r.get("recommendations", [])
        if recs:
            print(f"  第{i+1}次字段: {list(recs[0].keys())}")


if __name__ == "__main__":
    asyncio.run(main())
