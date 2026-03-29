# 社团招新智能匹配平台 - 技术设计文档

> 版本：v1.0 | 更新日期：2026-03-29

---

## 1. 技术栈总览

| 层级 | 技术选型 | 说明 |
|------|---------|------|
| 前端框架 | Vue 3 (Composition API) | SPA 单页应用 |
| 前端样式 | Tailwind CSS 3 | 原子化 CSS，响应式布局 |
| 前端构建 | Vite | 快速开发构建 |
| 前端路由 | Vue Router 4 | 路由管理 + 导航守卫 |
| 前端状态 | Pinia | 轻量状态管理 |
| HTTP 客户端 | Axios | API 请求封装 |
| 后端框架 | FastAPI (Python 3.11+) | 异步 API 框架 |
| ORM | SQLAlchemy 2.0 + aiosqlite | 异步 ORM |
| 数据库 | SQLite | 轻量文件数据库 |
| 数据库迁移 | Alembic | Schema 版本管理 |
| 认证 | JWT (python-jose) | Token 鉴权 |
| 密码 | bcrypt (passlib) | 密码哈希 |
| AI 接口 | PPIO 派欧云 (OpenAI SDK) | DeepSeek V3.2 |
| 部署 | Docker + Docker Compose | 容器化部署 |
| 构建管理 | Makefile | 一键构建/部署命令 |

---

## 2. 项目目录结构

```
meituan-ai-product/
├── docs/                          # 项目文档
│   ├── PRD.md                     # 产品需求文档
│   └── TECH_DESIGN.md             # 技术设计文档
├── frontend/                      # 前端项目
│   ├── public/
│   ├── src/
│   │   ├── api/                   # API 请求封装
│   │   │   ├── index.ts           # Axios 实例 + 拦截器
│   │   │   ├── auth.ts            # 认证相关 API
│   │   │   ├── club.ts            # 社团相关 API
│   │   │   ├── application.ts     # 报名相关 API
│   │   │   ├── recommend.ts       # AI 推荐 API
│   │   │   ├── notification.ts    # 通知相关 API
│   │   │   └── admin.ts           # 管理员 API
│   │   ├── components/            # 通用组件
│   │   │   ├── layout/            # 布局组件
│   │   │   │   ├── AppHeader.vue
│   │   │   │   ├── AppSidebar.vue
│   │   │   │   └── AppLayout.vue
│   │   │   ├── common/            # 公共组件
│   │   │   │   ├── TagFilter.vue
│   │   │   │   ├── StatusBadge.vue
│   │   │   │   ├── NotificationBell.vue
│   │   │   │   └── Pagination.vue
│   │   │   └── club/              # 社团相关组件
│   │   │       ├── ClubCard.vue
│   │   │       └── ClubDetail.vue
│   │   ├── views/                 # 页面视图
│   │   │   ├── auth/
│   │   │   │   ├── LoginView.vue
│   │   │   │   └── RegisterView.vue
│   │   │   ├── student/           # 新生端页面
│   │   │   │   ├── HomeView.vue
│   │   │   │   ├── ClubDetailView.vue
│   │   │   │   ├── RecommendView.vue
│   │   │   │   ├── ApplyView.vue
│   │   │   │   ├── MyApplicationsView.vue
│   │   │   │   ├── NotificationsView.vue
│   │   │   │   └── ProfileView.vue
│   │   │   ├── organizer/         # 社团组织者页面
│   │   │   │   ├── DashboardView.vue
│   │   │   │   ├── ClubEditView.vue
│   │   │   │   ├── ApplicationsView.vue
│   │   │   │   ├── ApplicationDetailView.vue
│   │   │   │   └── InterviewsView.vue
│   │   │   └── admin/             # 管理员页面
│   │   │       ├── DashboardView.vue
│   │   │       ├── UsersView.vue
│   │   │       ├── ClubsView.vue
│   │   │       └── SettingsView.vue
│   │   ├── router/
│   │   │   └── index.ts           # 路由配置 + 权限守卫
│   │   ├── stores/                # Pinia 状态管理
│   │   │   ├── auth.ts
│   │   │   ├── club.ts
│   │   │   └── notification.ts
│   │   ├── types/                 # TypeScript 类型定义
│   │   │   └── index.ts
│   │   ├── utils/                 # 工具函数
│   │   │   └── index.ts
│   │   ├── App.vue
│   │   └── main.ts
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── package.json
├── backend/                       # 后端项目
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI 入口
│   │   ├── config.py              # 配置管理
│   │   ├── database.py            # 数据库连接
│   │   ├── models/                # SQLAlchemy 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── club.py
│   │   │   ├── application.py
│   │   │   └── notification.py
│   │   ├── schemas/               # Pydantic 请求/响应模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── club.py
│   │   │   ├── application.py
│   │   │   └── notification.py
│   │   ├── api/                   # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── deps.py            # 依赖注入（认证、权限）
│   │   │   ├── auth.py            # 认证接口
│   │   │   ├── clubs.py           # 社团接口
│   │   │   ├── applications.py    # 报名接口
│   │   │   ├── recommend.py       # AI 推荐接口
│   │   │   ├── notifications.py   # 通知接口
│   │   │   └── admin.py           # 管理员接口
│   │   ├── services/              # 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── club_service.py
│   │   │   ├── application_service.py
│   │   │   ├── recommend_service.py
│   │   │   └── notification_service.py
│   │   └── utils/                 # 工具模块
│   │       ├── __init__.py
│   │       └── security.py        # JWT + 密码工具
│   ├── alembic/                   # 数据库迁移
│   │   ├── versions/
│   │   └── env.py
│   ├── alembic.ini
│   ├── seed.py                    # 示例数据填充脚本
│   └── requirements.txt
├── docker/
│   ├── frontend/
│   │   └── Dockerfile
│   ├── backend/
│   │   └── Dockerfile
│   └── nginx/
│       └── nginx.conf             # Nginx 反向代理配置
├── docker-compose.yml
├── Makefile
├── .env.example                   # 环境变量模板
└── README.md
```

---

## 3. 数据库设计

### 3.1 ER 关系图

```
┌──────────┐     ┌──────────────┐     ┌──────────┐
│  users   │────<│ applications │>────│  clubs   │
└──────────┘     └──────────────┘     └──────────┘
     │                                      │
     │           ┌───────────────┐          │
     └──────────<│ notifications │          │
                 └───────────────┘          │
                                            │
     ┌──────────────┐                       │
     │  club_tags   │>──────────────────────┘
     └──────────────┘

     ┌──────────────┐     ┌──────────┐
     │  user_tags   │>────│  users   │
     └──────────────┘     └──────────┘
```

### 3.2 数据表定义

#### users 用户表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 用户 ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| password_hash | VARCHAR(128) | NOT NULL | 密码哈希 |
| name | VARCHAR(50) | NOT NULL | 真实姓名 |
| student_id | VARCHAR(20) | UNIQUE, NOT NULL | 学号 |
| college | VARCHAR(100) | NOT NULL | 学院 |
| grade | VARCHAR(20) | NOT NULL | 年级 |
| phone | VARCHAR(20) | NOT NULL | 手机号 |
| role | VARCHAR(20) | NOT NULL, DEFAULT 'student' | 角色：student/organizer/admin/super_admin |
| bio | TEXT | NULLABLE | 自我描述（AI 推荐用） |
| avatar_url | VARCHAR(255) | NULLABLE | 头像 URL |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

#### clubs 社团表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 社团 ID |
| name | VARCHAR(100) | UNIQUE, NOT NULL | 社团名称 |
| description | TEXT | NOT NULL | 社团详细介绍 |
| summary | VARCHAR(500) | NOT NULL | 社团简介摘要（AI 推荐用） |
| logo_url | VARCHAR(255) | NULLABLE | Logo 图片 URL |
| category | VARCHAR(50) | NOT NULL | 分类：学术科技/文化艺术/体育运动/公益志愿/创新创业/生活娱乐 |
| contact_info | VARCHAR(255) | NULLABLE | 联系方式 |
| recruitment_status | VARCHAR(20) | NOT NULL, DEFAULT 'closed' | 招新状态：open/upcoming/closed |
| recruitment_desc | TEXT | NULLABLE | 招新说明 |
| recruitment_quota | INTEGER | NULLABLE | 招新名额 |
| recruitment_deadline | DATETIME | NULLABLE | 招新截止时间 |
| organizer_id | INTEGER | FK → users.id | 社团负责人 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

#### club_tags 社团标签表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 记录 ID |
| club_id | INTEGER | FK → clubs.id | 社团 ID |
| tag | VARCHAR(50) | NOT NULL | 标签名称 |

#### user_tags 用户兴趣标签表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 记录 ID |
| user_id | INTEGER | FK → users.id | 用户 ID |
| tag | VARCHAR(50) | NOT NULL | 兴趣标签 |

#### applications 报名申请表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 申请 ID |
| user_id | INTEGER | FK → users.id | 申请人 |
| club_id | INTEGER | FK → clubs.id | 目标社团 |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'pending' | 状态：pending/approved/rejected/interview_notified/accepted/not_accepted |
| self_intro | TEXT | NOT NULL | 自我介绍 |
| reason | TEXT | NOT NULL | 加入理由 |
| experience | TEXT | NULLABLE | 相关经历/特长 |
| reject_reason | TEXT | NULLABLE | 拒绝理由 |
| interview_time | DATETIME | NULLABLE | 面试时间 |
| interview_location | VARCHAR(255) | NULLABLE | 面试地点 |
| interview_notes | TEXT | NULLABLE | 面试注意事项 |
| created_at | DATETIME | NOT NULL | 申请时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**唯一约束**：`UNIQUE(user_id, club_id)` — 同一社团不可重复报名

#### notifications 通知表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 通知 ID |
| user_id | INTEGER | FK → users.id | 接收用户 |
| title | VARCHAR(200) | NOT NULL | 通知标题 |
| content | TEXT | NOT NULL | 通知内容 |
| type | VARCHAR(50) | NOT NULL | 类型：application_submitted/review_result/interview/admission/new_application |
| related_id | INTEGER | NULLABLE | 关联业务 ID（如 application_id） |
| is_read | BOOLEAN | NOT NULL, DEFAULT FALSE | 是否已读 |
| created_at | DATETIME | NOT NULL | 创建时间 |

#### recommend_cache 推荐缓存表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, AUTO | 记录 ID |
| user_id | INTEGER | FK → users.id, UNIQUE | 用户 ID |
| result_json | TEXT | NOT NULL | 推荐结果 JSON |
| user_tags_hash | VARCHAR(64) | NOT NULL | 用户标签 + bio 的哈希值 |
| created_at | DATETIME | NOT NULL | 缓存时间 |

---

## 4. API 接口设计

### 4.1 认证接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/auth/register` | 用户注册 | 公开 |
| POST | `/api/auth/login` | 用户登录，返回 JWT | 公开 |
| GET | `/api/auth/me` | 获取当前用户信息 | 登录用户 |
| PUT | `/api/auth/profile` | 更新个人信息 | 登录用户 |
| PUT | `/api/auth/tags` | 更新兴趣标签 | 登录用户 |

### 4.2 社团接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/clubs` | 社团列表（支持筛选/分页） | 登录用户 |
| GET | `/api/clubs/:id` | 社团详情 | 登录用户 |
| PUT | `/api/clubs/:id` | 更新社团信息 | 社团组织者 |
| PUT | `/api/clubs/:id/recruitment` | 更新招新状态 | 社团组织者 |

### 4.3 AI 推荐接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/recommend` | 获取 AI 推荐结果 | 登录用户 |

**请求体**：无（后端从当前用户画像读取）

**响应示例**：
```json
{
  "recommendations": [
    {
      "club_id": 1,
      "club_name": "计算机协会",
      "match_score": 95,
      "reason": "你对编程和人工智能的兴趣与计算机协会高度匹配，该社团定期举办算法竞赛和 AI 项目实战，非常适合你的技术发展方向。",
      "tags": ["编程", "算法", "人工智能"]
    }
  ],
  "cached": false
}
```

### 4.4 报名接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/applications` | 提交报名申请 | 新生 |
| GET | `/api/applications/my` | 我的报名列表 | 新生 |
| GET | `/api/applications/club/:club_id` | 社团报名列表 | 社团组织者 |
| GET | `/api/applications/:id` | 报名详情 | 申请人/组织者 |
| PUT | `/api/applications/:id/review` | 审核（通过/拒绝） | 社团组织者 |
| PUT | `/api/applications/:id/interview` | 发送面试通知 | 社团组织者 |
| PUT | `/api/applications/:id/admit` | 录取/未录取 | 社团组织者 |

### 4.5 通知接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/notifications` | 通知列表 | 登录用户 |
| GET | `/api/notifications/unread-count` | 未读数量 | 登录用户 |
| PUT | `/api/notifications/:id/read` | 标记已读 | 登录用户 |
| PUT | `/api/notifications/read-all` | 全部标记已读 | 登录用户 |

### 4.6 管理员接口

| 方法 | 路径 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/admin/users` | 用户列表 | 管理员 |
| PUT | `/api/admin/users/:id/role` | 分配角色 | 管理员/超管 |
| POST | `/api/admin/clubs` | 创建社团 | 管理员 |
| DELETE | `/api/admin/clubs/:id` | 删除社团 | 管理员 |
| PUT | `/api/admin/clubs/:id/organizer` | 绑定组织者 | 管理员 |
| GET | `/api/admin/stats` | 全局统计数据 | 管理员 |

---

## 5. AI 智能推荐设计

### 5.1 架构

```
┌─────────┐     ┌─────────────┐     ┌──────────────┐     ┌──────────┐
│  前端    │────>│  FastAPI     │────>│ PPIO API     │────>│ DeepSeek │
│ 推荐按钮 │     │ /api/recommend│     │ OpenAI SDK   │     │ V3.2     │
└─────────┘     └─────────────┘     └──────────────┘     └──────────┘
                       │
                       ├── 1. 查询用户画像（tags + bio）
                       ├── 2. 查询所有招新中社团摘要
                       ├── 3. 检查缓存是否命中
                       ├── 4. 拼装 Prompt
                       ├── 5. 调用 LLM
                       └── 6. 解析结果 + 写缓存
```

### 5.2 Prompt 设计

```python
SYSTEM_PROMPT = """你是一个高校社团推荐助手。根据学生的兴趣标签和自我描述，
从给定的社团列表中推荐最匹配的5个社团。

输出要求：
1. 严格按 JSON 格式输出
2. 每个推荐包含：club_id、match_score（0-100）、reason（2-3句话）
3. 按 match_score 降序排列
4. reason 要具体说明为什么匹配，不要泛泛而谈"""

USER_PROMPT_TEMPLATE = """
## 学生画像
- 兴趣标签：{user_tags}
- 自我描述：{user_bio}

## 可选社团列表
{clubs_json}

请推荐最匹配的5个社团，以 JSON 数组格式输出：
[{{"club_id": 1, "match_score": 95, "reason": "推荐理由"}}]
"""
```

### 5.3 社团摘要压缩策略

每个社团压缩为约 100-150 字的结构化摘要：

```json
{
  "id": 1,
  "name": "计算机协会",
  "category": "学术科技",
  "tags": ["编程", "算法", "人工智能"],
  "summary": "面向全校计算机爱好者，定期举办编程竞赛、技术分享和 AI 项目实战。"
}
```

100 个社团 ≈ 15K 字符 ≈ 6K tokens，远在 DeepSeek V3.2 的 164K 上下文窗口之内。

### 5.4 缓存策略

- 缓存键：`user_id` + `hash(user_tags + user_bio)`
- 缓存有效期：24 小时
- 失效条件：用户修改兴趣标签或自我描述时，删除对应缓存

---

## 6. 认证与权限设计

### 6.1 JWT Token

```python
# Token Payload
{
    "sub": user_id,       # 用户 ID
    "role": "student",    # 用户角色
    "exp": timestamp      # 过期时间（24h）
}
```

### 6.2 权限中间件

```python
# 依赖注入方式实现权限检查
def require_role(allowed_roles: list[str]):
    async def dependency(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="权限不足")
        return current_user
    return dependency

# 使用示例
@router.put("/users/{user_id}/role")
async def assign_role(
    user_id: int,
    current_user: User = Depends(require_role(["admin", "super_admin"]))
):
    ...
```

### 6.3 角色继承

```
super_admin → 拥有 admin 的所有权限 + 分配 admin 角色
admin       → 拥有 organizer 的所有权限 + 用户管理 + 社团管理
organizer   → 拥有 student 的所有权限 + 社团招新管理
student     → 基础权限（浏览、报名、接收通知）
```

---

## 7. 部署方案

### 7.1 Docker Compose 架构

```yaml
services:
  frontend:        # Vue 3 生产构建 → Nginx 静态托管
    build: ./docker/frontend
    ports: ["80:80"]

  backend:         # FastAPI + Uvicorn
    build: ./docker/backend
    ports: ["8000:8000"]
    volumes:
      - ./data:/app/data    # SQLite 数据持久化
    env_file: .env
```

### 7.2 Nginx 配置

```
/ → 前端静态文件（Vue SPA）
/api/* → 反向代理到 backend:8000
```

前端 Nginx 同时承担反向代理职责，将 `/api` 请求转发到后端服务。

### 7.3 Makefile 命令

| 命令 | 说明 |
|------|------|
| `make dev` | 启动本地开发环境（前后端分别启动） |
| `make build` | 构建 Docker 镜像 |
| `make up` | Docker Compose 启动 |
| `make down` | Docker Compose 停止 |
| `make seed` | 填充示例数据 |
| `make logs` | 查看日志 |
| `make clean` | 清理构建产物 |

### 7.4 环境变量

```bash
# .env.example
# 数据库
DATABASE_URL=sqlite:///./data/app.db

# JWT
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24

# PPIO AI
PPIO_API_KEY=your-ppio-api-key
PPIO_BASE_URL=https://api.ppio.com/openai
PPIO_MODEL=deepseek/deepseek-v3

# 超级管理员预设账号
SUPER_ADMIN_USERNAME=admin
SUPER_ADMIN_PASSWORD=admin123456

# 服务配置
BACKEND_PORT=8000
FRONTEND_PORT=80
```

### 7.5 源码部署

不依赖 Docker 时，可直接源码部署：

```bash
# 后端
cd backend
pip install -r requirements.txt
python seed.py              # 初始化数据库 + 示例数据
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 前端
cd frontend
npm install
npm run build               # 产出 dist/
# 将 dist/ 部署到任意静态服务器（Nginx/Caddy 等）
```

---

## 8. 开发计划

### Phase 1：基础框架搭建

- [ ] 初始化前端项目（Vue 3 + Vite + Tailwind CSS + TypeScript）
- [ ] 初始化后端项目（FastAPI + SQLAlchemy + Alembic）
- [ ] 数据库模型定义 + 迁移
- [ ] 用户认证（注册/登录/JWT）
- [ ] Docker + Docker Compose 基础配置
- [ ] Makefile 基础命令

### Phase 2：核心功能开发

- [ ] 社团列表展示 + 标签筛选 + 搜索
- [ ] 社团详情页
- [ ] 报名申请提交
- [ ] 报名审核（通过/拒绝）
- [ ] 站内通知

### Phase 3：AI 推荐 + 进阶功能

- [ ] 用户兴趣画像采集
- [ ] AI 智能推荐（PPIO DeepSeek V3.2）
- [ ] 面试通知 + 录取管理
- [ ] 推荐结果缓存

### Phase 4：管理后台 + 部署

- [ ] 管理员用户管理 + 角色分配
- [ ] 管理员社团管理
- [ ] 全局数据看板
- [ ] 示例数据填充脚本
- [ ] 生产环境 Docker 镜像优化
- [ ] README 编写
