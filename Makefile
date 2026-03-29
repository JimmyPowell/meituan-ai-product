.PHONY: help dev-backend dev-frontend build up down logs seed clean migrate

CONDA_ENV = club-platform
BACKEND_DIR = backend
FRONTEND_DIR = frontend

help: ## 显示帮助信息
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# === 开发环境 ===

dev-backend: ## 启动后端开发服务器
	cd $(BACKEND_DIR) && conda run -n $(CONDA_ENV) uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## 启动前端开发服务器
	cd $(FRONTEND_DIR) && npm run dev

dev: ## 同时启动前后端（需要两个终端）
	@echo "请在两个终端分别运行："
	@echo "  make dev-backend"
	@echo "  make dev-frontend"

# === 数据库 ===

migrate: ## 生成并应用数据库迁移
	cd $(BACKEND_DIR) && conda run -n $(CONDA_ENV) alembic revision --autogenerate -m "auto migration"
	cd $(BACKEND_DIR) && conda run -n $(CONDA_ENV) alembic upgrade head

seed: ## 填充示例数据
	cd $(BACKEND_DIR) && conda run -n $(CONDA_ENV) python seed.py

# === Docker ===

build: ## 构建 Docker 镜像
	docker compose build

up: ## 启动 Docker Compose 服务
	docker compose up -d

down: ## 停止 Docker Compose 服务
	docker compose down

logs: ## 查看 Docker 日志
	docker compose logs -f

# === 清理 ===

clean: ## 清理构建产物和数据库
	rm -rf $(BACKEND_DIR)/data/app.db
	rm -rf $(FRONTEND_DIR)/dist
	@echo "清理完成"
