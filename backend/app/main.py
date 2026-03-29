from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, async_session
from app.services.auth_service import create_super_admin
from app.api import auth, clubs, applications, recommend, notifications, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库 + 创建超级管理员
    await init_db()
    async with async_session() as db:
        await create_super_admin(db, settings.SUPER_ADMIN_USERNAME, settings.SUPER_ADMIN_PASSWORD)
    yield


app = FastAPI(
    title="社团招新智能匹配平台",
    description="基于 AI 的高校社团招新与智能推荐系统",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(clubs.router)
app.include_router(applications.router)
app.include_router(recommend.router)
app.include_router(notifications.router)
app.include_router(admin.router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "社团招新智能匹配平台运行中"}
