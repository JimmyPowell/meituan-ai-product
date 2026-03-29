from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # 数据库
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/app.db"

    # JWT
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24

    # PPIO AI
    PPIO_API_KEY: str = ""
    PPIO_BASE_URL: str = "https://api.ppio.com/openai"
    PPIO_MODEL: str = "deepseek/deepseek-v3"

    # 超级管理员预设账号
    SUPER_ADMIN_USERNAME: str = "admin"
    SUPER_ADMIN_PASSWORD: str = "admin123456"

    # 服务配置
    BACKEND_PORT: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

# 确保数据目录存在
DATA_DIR = Path("./data")
DATA_DIR.mkdir(exist_ok=True)
