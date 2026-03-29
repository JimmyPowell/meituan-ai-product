"""示例数据填充脚本：创建预置社团 + 测试用户"""
import asyncio

from app.config import settings
from app.database import engine, async_session, Base
from app.models import *  # noqa: F401, F403 — 确保所有模型注册
from app.services.auth_service import create_super_admin, register_user
from app.services.club_service import create_club


SAMPLE_CLUBS = [
    {
        "name": "计算机协会",
        "category": "学术科技",
        "summary": "面向全校计算机爱好者，定期举办编程竞赛、技术分享和 AI 项目实战。",
        "description": "计算机协会成立于2010年，是校内最具影响力的技术社团之一。我们定期举办算法竞赛、黑客马拉松、技术讲座，涵盖人工智能、Web开发、网络安全等方向。无论你是编程新手还是竞赛老将，都能在这里找到志同道合的伙伴。",
        "tags": ["编程", "算法", "人工智能", "Web开发"],
        "contact_info": "QQ群：123456789",
        "recruitment_status": "open",
        "recruitment_desc": "欢迎所有对编程感兴趣的同学加入！零基础也没关系，我们有完善的培训体系。",
        "recruitment_quota": 50,
    },
    {
        "name": "摄影社",
        "category": "文化艺术",
        "summary": "用镜头记录校园生活，探索光影艺术，培养视觉创作能力。",
        "description": "摄影社致力于培养同学们的摄影技能和审美能力。我们提供从入门到进阶的系统课程，包括构图技巧、后期处理、人像摄影等。每学期组织多次外拍活动和摄影展览。",
        "tags": ["摄影", "后期", "视觉创作", "艺术"],
        "contact_info": "微信公众号：校园摄影社",
        "recruitment_status": "open",
        "recruitment_desc": "热爱摄影的你，快来加入我们！有无相机均可。",
        "recruitment_quota": 30,
    },
    {
        "name": "篮球俱乐部",
        "category": "体育运动",
        "summary": "校级篮球竞技平台，提供专业训练和丰富的校际比赛机会。",
        "description": "篮球俱乐部是校内规模最大的体育社团。我们有专业教练指导训练，每周固定训练时间，定期参加校际联赛和友谊赛。不论你是校队水平还是业余爱好者，都能在这里享受篮球的乐趣。",
        "tags": ["篮球", "体育竞技", "团队合作"],
        "contact_info": "联系人：李教练 138-0000-0001",
        "recruitment_status": "open",
        "recruitment_desc": "热爱篮球的同学们，我们等你来投篮！",
        "recruitment_quota": 40,
    },
    {
        "name": "话剧社",
        "category": "文化艺术",
        "summary": "校园话剧表演平台，从编剧到舞台，体验完整的戏剧创作过程。",
        "description": "话剧社每学期排演2-3部话剧作品，涵盖经典名剧改编和原创剧目。社团下设编剧组、导演组、演员组、舞美组等，同学们可以根据兴趣选择方向。我们的作品多次获得省级大学生戏剧节奖项。",
        "tags": ["表演", "话剧", "舞台艺术", "编剧"],
        "contact_info": "邮箱：drama@school.edu",
        "recruitment_status": "open",
        "recruitment_desc": "无论你想演还是想导，这里都有你的舞台！",
        "recruitment_quota": 25,
    },
    {
        "name": "辩论队",
        "category": "学术科技",
        "summary": "锻炼逻辑思维和口才表达，参加各级辩论赛事。",
        "description": "辩论队专注于培养同学们的逻辑思维、批判性思考和公共演讲能力。我们每周进行模拟辩论训练，定期邀请专业辩手指导。队伍曾多次代表学校参加全国大学生辩论赛并取得优异成绩。",
        "tags": ["辩论", "逻辑思维", "演讲", "批判性思考"],
        "contact_info": "联系人：张队长 139-0000-0002",
        "recruitment_status": "open",
        "recruitment_desc": "如果你善于思辨，乐于表达，辩论队欢迎你！",
        "recruitment_quota": 20,
    },
    {
        "name": "青年志愿者协会",
        "category": "公益志愿",
        "summary": "组织校内外志愿服务活动，传递爱心与社会责任。",
        "description": "青年志愿者协会是学校最大的公益组织，每年组织百余场志愿服务活动，包括社区服务、支教助学、环保行动、大型赛事志愿服务等。加入我们，用行动温暖世界。",
        "tags": ["公益", "志愿服务", "社会实践", "支教"],
        "contact_info": "微信：volunteer2024",
        "recruitment_status": "open",
        "recruitment_desc": "有爱心、有责任感的你，快来加入志愿者大家庭！",
        "recruitment_quota": 100,
    },
    {
        "name": "创业俱乐部",
        "category": "创新创业",
        "summary": "对接创业资源，举办创业大赛，孵化学生创业项目。",
        "description": "创业俱乐部致力于培养同学们的创新创业意识和能力。我们定期举办创业讲座、商业计划书大赛、创业沙龙，并与校外企业和投资机构保持紧密合作，为有创业想法的同学提供资源和指导。",
        "tags": ["创业", "商业", "项目管理", "创新"],
        "contact_info": "地址：创新创业中心301室",
        "recruitment_status": "open",
        "recruitment_desc": "有想法、有激情？来创业俱乐部，让梦想落地！",
        "recruitment_quota": 35,
    },
    {
        "name": "吉他社",
        "category": "文化艺术",
        "summary": "零基础到进阶的吉他教学，定期举办校园弹唱会。",
        "description": "吉他社为热爱音乐的同学提供系统的吉他学习课程，从零基础入门到进阶指弹、乐队合奏。每学期举办校园弹唱会和音乐节，是展示才华的绝佳平台。",
        "tags": ["吉他", "音乐", "乐队", "弹唱"],
        "contact_info": "QQ群：987654321",
        "recruitment_status": "open",
        "recruitment_desc": "会不会弹都没关系，只要你热爱音乐！",
        "recruitment_quota": 45,
    },
    {
        "name": "足球社",
        "category": "体育运动",
        "summary": "校园足球爱好者的家园，组织联赛和友谊赛。",
        "description": "足球社是足球爱好者的聚集地，我们每周组织训练和内部对抗赛，并代表学校参加各级足球联赛。社团氛围轻松友好，无论技术水平高低，都能在绿茵场上找到快乐。",
        "tags": ["足球", "体育竞技", "团队运动"],
        "contact_info": "联系人：王社长 137-0000-0003",
        "recruitment_status": "open",
        "recruitment_desc": "爱足球的你，来一起在绿茵场上奔跑吧！",
        "recruitment_quota": 35,
    },
    {
        "name": "动漫社",
        "category": "生活娱乐",
        "summary": "动漫文化爱好者社区，涵盖动画、漫画、Cosplay、同人创作。",
        "description": "动漫社是校内最活跃的二次元社团，定期举办动漫放映会、cosplay摄影活动、同人创作交流会和漫展组团。无论你是追番达人还是coser，都能在这里找到同好。",
        "tags": ["动漫", "cosplay", "二次元", "同人创作"],
        "contact_info": "B站：校园动漫社official",
        "recruitment_status": "open",
        "recruitment_desc": "二次元的小伙伴们，这里是你们的主场！",
        "recruitment_quota": 60,
    },
    {
        "name": "书法协会",
        "category": "文化艺术",
        "summary": "传承书法艺术，感受汉字之美，提升文化修养。",
        "description": "书法协会以传承和弘扬中华书法艺术为宗旨，提供楷书、行书、隶书等多种书体的教学课程。定期举办书法展览、笔会交流和文化讲座，是修身养性的理想社团。",
        "tags": ["书法", "国学", "传统文化", "艺术"],
        "contact_info": "地址：文化活动中心205室",
        "recruitment_status": "closed",
        "recruitment_desc": "本学期招新已结束，敬请关注下学期通知。",
        "recruitment_quota": 20,
    },
    {
        "name": "机器人实验室",
        "category": "学术科技",
        "summary": "机器人设计与开发平台，参加RoboMaster等顶级赛事。",
        "description": "机器人实验室是学校重点支持的科技创新团队，拥有专业的实验设备和指导教师。我们参加RoboMaster机甲大师赛、全国大学生机器人大赛等顶级赛事，涵盖机械设计、电子控制、视觉算法等方向。",
        "tags": ["机器人", "电子", "硬件", "嵌入式", "RoboMaster"],
        "contact_info": "地址：工程实训中心B栋3楼",
        "recruitment_status": "open",
        "recruitment_desc": "对机器人感兴趣？欢迎加入我们的技术团队！需要通过简单的技术面试。",
        "recruitment_quota": 15,
    },
]

SAMPLE_USERS = [
    {
        "username": "student1",
        "password": "123456",
        "name": "张三",
        "student_id": "2024001",
        "college": "计算机学院",
        "grade": "2024级",
        "phone": "13800000001",
    },
    {
        "username": "student2",
        "password": "123456",
        "name": "李四",
        "student_id": "2024002",
        "college": "文学院",
        "grade": "2024级",
        "phone": "13800000002",
    },
    {
        "username": "student3",
        "password": "123456",
        "name": "王五",
        "student_id": "2024003",
        "college": "体育学院",
        "grade": "2024级",
        "phone": "13800000003",
    },
]


async def seed():
    # 创建所有表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # 创建超级管理员
        await create_super_admin(db, settings.SUPER_ADMIN_USERNAME, settings.SUPER_ADMIN_PASSWORD)
        print(f"✓ 超级管理员已创建: {settings.SUPER_ADMIN_USERNAME}")

        # 创建示例社团
        for club_data in SAMPLE_CLUBS:
            from sqlalchemy import select
            from app.models.club import Club
            result = await db.execute(select(Club).where(Club.name == club_data["name"]))
            if result.scalar_one_or_none():
                print(f"  - 社团已存在，跳过: {club_data['name']}")
                continue
            await create_club(db, **club_data)
            print(f"✓ 社团已创建: {club_data['name']}")

        # 创建示例用户
        for user_data in SAMPLE_USERS:
            try:
                await register_user(db, **user_data)
                print(f"✓ 用户已创建: {user_data['username']}")
            except ValueError:
                print(f"  - 用户已存在，跳过: {user_data['username']}")

    print("\n🎉 示例数据填充完成！")


if __name__ == "__main__":
    asyncio.run(seed())
