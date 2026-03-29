"""测试 PPIO LLM 调用的 JSON 输出稳定性"""
import asyncio
import json
import sys
sys.path.insert(0, ".")

from openai import AsyncOpenAI
from app.config import settings

SYSTEM_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签和自我描述，从给定的社团列表中推荐最匹配的5个社团。

要求：
1. 按 match_score 降序排列
2. reason 要具体说明为什么匹配，结合学生的兴趣和社团特点（2-3句话）
3. 如果招新中的社团不足5个，就推荐所有可推荐的社团
4. summary 是一段面向学生的整体推荐总结（3-5句话），用第二人称"你"，语气亲切自然"""

RECOMMEND_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "club_recommendations",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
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

SIMPLE_JSON_FORMAT = {"type": "json_object"}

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

SUMMARY_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签、自我描述和可选社团列表，用3-5句话向学生推荐适合的社团方向。

要求：
- 用第二人称"你"，语气亲切自然
- 提及2-3个你认为最匹配的社团名称
- 简要说明为什么这些社团适合该学生
- 不要输出 JSON、列表或结构化数据，只输出自然语言段落"""


async def test_json_schema():
    """测试1：response_format=json_schema"""
    print("=" * 60)
    print("测试1：response_format=json_schema (strict)")
    print("=" * 60)
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    try:
        response = await client.chat.completions.create(
            model=settings.PPIO_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": USER_PROMPT},
            ],
            temperature=0.7,
            max_tokens=2000,
            response_format=RECOMMEND_SCHEMA,
        )
        content = response.choices[0].message.content
        print(f"原始返回长度: {len(content)}")
        print(f"前200字符: {content[:200]}")
        result = json.loads(content)
        print(f"✅ JSON 解析成功")
        print(f"  summary: {result.get('summary', 'N/A')[:80]}...")
        print(f"  推荐数: {len(result.get('recommendations', []))}")
        return "success"
    except Exception as e:
        print(f"❌ 失败: {type(e).__name__}: {e}")
        return "fail"


async def test_json_object():
    """测试2：response_format=json_object"""
    print("\n" + "=" * 60)
    print("测试2：response_format=json_object (simple)")
    print("=" * 60)
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    try:
        response = await client.chat.completions.create(
            model=settings.PPIO_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + "\n\n请以JSON格式输出，包含summary和recommendations字段。"},
                {"role": "user", "content": USER_PROMPT},
            ],
            temperature=0.7,
            max_tokens=2000,
            response_format=SIMPLE_JSON_FORMAT,
        )
        content = response.choices[0].message.content
        print(f"原始返回长度: {len(content)}")
        print(f"前200字符: {content[:200]}")
        result = json.loads(content)
        print(f"✅ JSON 解析成功")
        print(f"  summary: {str(result.get('summary', 'N/A'))[:80]}...")
        recs = result.get("recommendations", [])
        print(f"  推荐数: {len(recs)}")
        if recs:
            print(f"  第一个: {recs[0].get('club_name')} ({recs[0].get('match_score')}分)")
        return "success"
    except Exception as e:
        print(f"❌ 失败: {type(e).__name__}: {e}")
        return "fail"


async def test_no_format():
    """测试3：不用 response_format，纯 prompt 让模型输出 JSON"""
    print("\n" + "=" * 60)
    print("测试3：无 response_format，纯 prompt")
    print("=" * 60)
    prompt_with_json = SYSTEM_PROMPT + """

严格以纯 JSON 格式输出，不要包含 markdown 代码块，不要包含任何非 JSON 内容。
JSON 结构：{"summary": "总结文本", "recommendations": [{"club_id": 1, "club_name": "名称", "match_score": 95, "reason": "理由", "tags": ["标签"]}]}"""

    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    try:
        response = await client.chat.completions.create(
            model=settings.PPIO_MODEL,
            messages=[
                {"role": "system", "content": prompt_with_json},
                {"role": "user", "content": USER_PROMPT},
            ],
            temperature=0.7,
            max_tokens=2000,
        )
        content = response.choices[0].message.content.strip()
        print(f"原始返回长度: {len(content)}")
        print(f"前100字符: {repr(content[:100])}")

        # 尝试清理
        if content.startswith("```"):
            lines = content.split("\n")
            content = "\n".join(lines[1:-1])
            print("  (去除了 markdown 代码块包裹)")

        result = json.loads(content)
        print(f"✅ JSON 解析成功")
        print(f"  summary: {str(result.get('summary', 'N/A'))[:80]}...")
        recs = result.get("recommendations", [])
        print(f"  推荐数: {len(recs)}")
        return "success"
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析失败: {e}")
        print(f"  原始内容前300字符: {content[:300]}")
        return "fail"
    except Exception as e:
        print(f"❌ 失败: {type(e).__name__}: {e}")
        return "fail"


async def test_stream_summary():
    """测试4：流式输出 summary（不含 JSON）"""
    print("\n" + "=" * 60)
    print("测试4：流式 summary 输出")
    print("=" * 60)
    client = AsyncOpenAI(base_url=settings.PPIO_BASE_URL, api_key=settings.PPIO_API_KEY)
    try:
        stream = await client.chat.completions.create(
            model=settings.PPIO_MODEL,
            messages=[
                {"role": "system", "content": SUMMARY_PROMPT},
                {"role": "user", "content": USER_PROMPT},
            ],
            temperature=0.7,
            max_tokens=500,
            stream=True,
        )
        full = ""
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                full += chunk.choices[0].delta.content
        print(f"流式输出完成，长度: {len(full)}")
        print(f"内容: {full}")
        has_json = "{" in full or "[" in full
        print(f"包含 JSON 字符: {'⚠️ 是' if has_json else '✅ 否'}")
        return "success"
    except Exception as e:
        print(f"❌ 失败: {type(e).__name__}: {e}")
        return "fail"


async def main():
    print(f"PPIO Model: {settings.PPIO_MODEL}")
    print(f"PPIO URL: {settings.PPIO_BASE_URL}")
    print(f"API Key: {settings.PPIO_API_KEY[:10]}...{settings.PPIO_API_KEY[-5:]}")
    print()

    results = {}
    results["json_schema"] = await test_json_schema()
    results["json_object"] = await test_json_object()
    results["no_format"] = await test_no_format()
    results["stream_summary"] = await test_stream_summary()

    print("\n" + "=" * 60)
    print("汇总")
    print("=" * 60)
    for name, status in results.items():
        icon = "✅" if status == "success" else "❌"
        print(f"  {icon} {name}: {status}")

    # 推荐最佳方案
    print("\n推荐方案：")
    if results["json_schema"] == "success":
        print("  → 非流式用 json_schema，流式用 stream_summary + json_schema 第二步")
    elif results["json_object"] == "success":
        print("  → 非流式用 json_object，流式用 stream_summary + json_object 第二步")
    else:
        print("  → 非流式用纯 prompt + JSON 提取兜底，流式用 stream_summary + 纯 prompt 第二步")


if __name__ == "__main__":
    asyncio.run(main())
