# FastAPI 求职学习计划

## 概述

从模板项目出发，以"先讲后练"方式系统学习 FastAPI，覆盖面试高频考点。每个章节遵循：**概念讲解 → 动手编码 → 面试要点总结**。

**学习者画像**：Python 初学者（需补充前置知识）
**学习方式**：先讲概念原理，再写代码实践，最后总结面试要点
**目标**：能独立开发 FastAPI 项目，通过 FastAPI 相关面试

---

## 当前状态分析

- 模板项目未初始化（占位符 `change_to_your_name` 未替换）
- 已有基础设施：pydantic-settings 配置管理、structlog 结构化日志、pytest 测试框架、Docker 多阶段构建、pre-commit hooks
- 缺少：FastAPI 本身、数据库、认证、中间件等所有 Web 框架相关内容

---

## 学习路线（10 个章节）

### 第 0 章：项目准备

**目标**：初始化模板，添加 FastAPI 依赖，确保开发环境可用

**操作**：
1. 运行 `bash scripts/init.sh learn-fastapi "Learning FastAPI"` 初始化项目名
2. `pixi add --feature prod --pypi fastapi` 添加 FastAPI
3. `pixi add --feature prod --pypi uvicorn` 添加 ASGI 服务器
4. `pixi add --feature dev --pypi httpx` 添加测试用 HTTP 客户端
5. 验证 `pixi install` 和 `pixi run test` 通过

**讲解要点**：
- 什么是 ASGI？与 WSGI 的区别？
- 为什么用 uvicorn 而不是 gunicorn？
- pixi 的 feature 机制：dev vs prod 环境分离

**产出**：可运行的开发环境，所有现有测试通过

---

### 第 1 章：Python 前置知识

**目标**：补充学习 FastAPI 必需的 Python 概念

**讲解内容**（每个概念 10-15 分钟）：

1. **类型注解（Type Hints）**
   - 基本类型：`str`, `int`, `float`, `bool`
   - 容器类型：`list[str]`, `dict[str, int]`, `Optional[str]`
   - 为什么 FastAPI 依赖类型注解？（自动校验、文档生成、IDE 支持）

2. **装饰器（Decorators）**
   - 函数是一等公民
   - `@app.get("/")` 背后的原理
   - 简单装饰器手写示例

3. **async/await 基础**
   - 同步 vs 异步：餐厅点餐的比喻
   - `async def` 和 `await` 的基本用法
   - FastAPI 中何时用 async、何时用 sync

4. **Pydantic 入门**
   - BaseModel：数据校验和序列化
   - Field：字段约束和元数据
   - 模板项目已有的 pydantic-settings 是什么

**实践**：
- 在 `src/learn_fastapi/primer/` 下写练习代码
- 类型注解练习、简单装饰器、async 函数、Pydantic 模型

**面试要点**：
- 类型注解的三大作用：校验、文档、IDE 补全
- FastAPI 路由装饰器本质是注册函数到路由表
- async 不是"更快"，而是"不阻塞"

---

### 第 2 章：FastAPI 第一个应用

**目标**：创建能运行的 FastAPI 应用，理解核心概念

**讲解内容**：

1. **FastAPI 应用实例**
   - `app = FastAPI()` 做了什么？
   - 应用生命周期：startup → handle requests → shutdown

2. **路由与路径操作**
   - `@app.get`, `@app.post`, `@app.put`, `@app.delete`
   - 路径参数 vs 查询参数
   - 路径顺序的重要性

3. **请求体（Request Body）**
   - Pydantic 模型作为请求体
   - JSON 自动解析与校验
   - 422 Unprocessable Entity 的含义

4. **响应模型**
   - `response_model` 参数
   - 自动过滤字段（如密码不返回）
   - 响应状态码设置

**代码结构**：
```
src/learn_fastapi/
├── __init__.py          # 更新：创建 FastAPI app
├── app.py               # 新增：FastAPI 应用实例
├── routers/             # 新增：路由模块
│   ├── __init__.py
│   └── items.py         # 示例 CRUD 路由
├── models/              # 新增：Pydantic 模型
│   ├── __init__.py
│   └── item.py          # Item 相关模型
├── config.py            # 已有：配置
└── core/                # 已有：日志等
```

**实践**：
- 创建 `app.py`，挂载到 `__main__.py`
- 实现 `/health` 健康检查端点
- 实现 items 的 CRUD 路由（内存存储）
- 添加 `pixi run dev` 任务启动开发服务器

**面试要点**：
- FastAPI 自动生成 OpenAPI 文档（/docs, /redoc）
- 路径参数在 URL 中，查询参数在 ? 后面
- 请求体用 Pydantic 模型，自动校验 + 文档
- response_model 可以过滤返回字段

---

### 第 3 章：Pydantic 深入

**目标**：掌握 Pydantic 模型设计，理解 FastAPI 数据校验的核心

**讲解内容**：

1. **模型设计模式**
   - 基础模型 vs 创建模型 vs 更新模型
   - `model_config = ConfigDict(...)`
   - 嵌套模型和列表

2. **字段校验**
   - `Field(min_length=, max_length=, ge=, le=, pattern=)`
   - `@field_validator` 自定义校验器
   - `@model_validator` 模型级校验

3. **序列化控制**
   - `model_dump()` 和 `model_dump_json()`
   - `exclude` / `include` 字段过滤
   - `alias` 别名（驼峰转蛇形）

4. **模板项目的 pydantic-settings 回顾**
   - BaseSettings vs BaseModel 的区别
   - 环境变量自动绑定

**实践**：
- 为 items 设计 ItemCreate / ItemUpdate / ItemResponse 三层模型
- 添加字段校验（名称长度、价格范围等）
- 实现自定义校验器

**面试要点**：
- 为什么需要 Create/Update/Response 多个模型？——最小暴露原则
- Pydantic v2 比 v1 快 5-50 倍（Rust 核心）
- field_validator 的 mode="before" vs "after"

---

### 第 4 章：依赖注入

**目标**：理解 FastAPI 最强大的特性——依赖注入系统

**讲解内容**：

1. **依赖注入概念**
   - 什么是依赖注入（DI）？为什么需要？
   - FastAPI 的 `Depends()` 机制
   - 依赖的解析和缓存

2. **常见用法**
   - 数据库会话注入
   - 分页参数复用
   - 认证用户注入

3. **全局依赖**
   - `dependencies=[Depends(...)]` 在 app/router 级别

4. **类作为依赖**
   - `__init__` 参数自动解析
   - 与函数依赖的对比

**实践**：
- 实现 `CommonQueryParams` 分页依赖
- 实现数据库会话依赖（为下一章准备）
- 重构 items 路由使用依赖注入

**面试要点**：
- Depends 的缓存机制：同一请求中相同依赖只执行一次
- DI 的好处：可测试、可复用、关注点分离
- FastAPI DI vs Spring DI 的区别（函数级 vs 类级）

---

### 第 5 章：数据库集成

**目标**：使用 SQLAlchemy + SQLite 实现持久化存储

**讲解内容**：

1. **ORM 概念**
   - 什么是 ORM？为什么用？
   - SQLAlchemy 2.0 的声明式模型

2. **数据库设置**
   - async engine 和 session
   - 模型定义（SQLAlchemy Model vs Pydantic Schema）
   - Alembic 迁移简介

3. **CRUD 操作**
   - 异步数据库操作模式
   - 事务管理
   - 常见查询模式

**新增依赖**：
- `pixi add --feature prod --pypi sqlalchemy`
- `pixi add --feature prod --pypi aiosqlite`（SQLite 异步驱动）
- `pixi add --feature dev --pypi alembic`

**代码结构**：
```
src/learn_fastapi/
├── db/                  # 新增
│   ├── __init__.py
│   ├── engine.py        # engine 和 session 工厂
│   ├── base.py          # 声明式基类
│   └── models.py        # SQLAlchemy ORM 模型
├── crud/                # 新增
│   ├── __init__.py
│   └── items.py         # 数据库 CRUD 操作
└── ...
```

**实践**：
- 定义 Item ORM 模型
- 实现异步数据库会话依赖
- 将内存 CRUD 替换为数据库 CRUD
- 配置 Alembic 并生成初始迁移

**面试要点**：
- Pydantic Schema vs SQLAlchemy Model 的职责分离
- async session 的使用模式
- N+1 查询问题及解决（joinedload/subqueryload）

---

### 第 6 章：认证与授权

**目标**：实现 JWT 认证，理解 OAuth2 流程

**讲解内容**：

1. **认证 vs 授权**
   - 认证：你是谁？
   - 授权：你能做什么？

2. **JWT 原理**
   - Header.Payload.Signature 结构
   - Access Token vs Refresh Token
   - 无状态认证的优缺点

3. **OAuth2 Password Flow**
   - FastAPI 的 `OAuth2PasswordBearer`
   - Token 获取和验证流程

4. **密码安全**
   - bcrypt/passlib 哈希
   - 永远不存明文密码

**新增依赖**：
- `pixi add --feature prod --pypi python-jose[cryptography]`
- `pixi add --feature prod --pypi passlib[bcrypt]`

**代码结构**：
```
src/learn_fastapi/
├── auth/                # 新增
│   ├── __init__.py
│   ├── jwt.py           # JWT 编解码
│   ├── password.py      # 密码哈希与验证
│   └── dependencies.py  # 获取当前用户依赖
├── routers/
│   ├── auth.py          # 新增：登录/注册路由
│   └── ...
├── models/
│   ├── user.py          # 新增：用户相关模型
│   └── ...
└── ...
```

**实践**：
- 实现用户注册和登录
- 实现 JWT token 生成和验证
- 实现获取当前用户的依赖
- 保护 items 路由需要认证

**面试要点**：
- JWT 无状态，服务端不存储 session，适合微服务
- OAuth2 Password Flow 适合第一方应用，第三方用 Authorization Code Flow
- 密码必须加盐哈希，不能用 MD5/SHA

---

### 第 7 章：中间件与错误处理

**目标**：理解中间件机制，实现全局错误处理

**讲解内容**：

1. **中间件概念**
   - 中间件洋葱模型
   - 请求进入 → 中间件1 → 中间件2 → 路由 → 中间件2 → 中间件1 → 响应返回

2. **CORS 中间件**
   - 为什么需要 CORS？
   - `CORSMiddleware` 配置

3. **自定义中间件**
   - 请求计时中间件
   - 请求 ID 追踪

4. **异常处理**
   - `@app.exception_handler`
   - 自定义业务异常
   - 结构化错误响应

**实践**：
- 添加 CORS 中间件
- 实现请求计时中间件
- 定义 `AppException` 自定义异常和全局处理器
- 统一错误响应格式

**面试要点**：
- 中间件执行顺序：添加顺序即洋葱层顺序
- CORS 是浏览器安全策略，不是服务器限制
- 全局异常处理器让错误响应一致，方便前端处理

---

### 第 8 章：测试

**目标**：掌握 FastAPI 应用的测试方法

**讲解内容**：

1. **TestClient**
   - 基于 httpx 的同步测试客户端
   - 不需要启动真实服务器

2. **测试策略**
   - 单元测试 vs 集成测试
   - 测试隔离：数据库、依赖覆盖

3. **依赖覆盖**
   - `app.dependency_overrides`
   - Mock 数据库、Mock 认证

4. **异步测试**
   - httpx.AsyncClient + pytest-asyncio
   - 何时需要异步测试

**新增依赖**：
- `pixi add --feature dev --pypi pytest-asyncio`

**实践**：
- 测试 items CRUD 端点
- 测试认证流程（注册、登录、访问受保护路由）
- 使用依赖覆盖 Mock 数据库
- 测试错误情况（404、422、401）

**面试要点**：
- TestClient 本质是 httpx 请求直接调用 ASGI app，不走网络
- dependency_overrides 是 FastAPI 测试的核心技巧
- 测试金字塔：多单元测试、少集成测试、极少 E2E 测试

---

### 第 9 章：进阶主题

**目标**：了解面试中可能出现的进阶话题

**讲解内容**（每个主题 15-20 分钟）：

1. **Background Tasks**
   - 适用场景：发邮件、日志记录
   - `BackgroundTasks` vs Celery

2. **文件上传**
   - `UploadFile` 类型
   - 大文件流式处理

3. **WebSocket**
   - 长连接通信
   - 聊天室示例

4. **应用配置与部署**
   - 多环境配置
   - Docker 部署（已有 Dockerfile，适配 FastAPI）
   - uvicorn workers 配置

**实践**：
- 实现文件上传端点
- 实现简单的 WebSocket 回声服务
- 更新 Dockerfile 入口为 uvicorn

**面试要点**：
- Background Tasks 适合轻量异步任务，重量级用 Celery
- UploadFile 是 SpooledTemporaryFile 封装，2MB 以下在内存
- WebSocket 不走 HTTP，是独立协议

---

### 第 10 章：面试冲刺

**目标**：梳理面试高频问题，模拟面试

**内容**：

1. **FastAPI 核心概念速答**
   - FastAPI vs Flask vs Django 对比
   - ASGI vs WSGI
   - 自动文档生成的原理

2. **项目架构讲解**
   - 如何组织一个 FastAPI 项目
   - 分层架构：Router → Service → CRUD → Model

3. **常见面试题演练**
   - "如何实现认证？"
   - "如何处理数据库迁移？"
   - "如何做错误处理？"
   - "FastAPI 的依赖注入怎么理解？"
   - "如何测试 FastAPI 应用？"

4. **代码走读**
   - 回顾整个项目，能流畅解释每一部分

---

## 执行约定

### 每章流程

1. **讲解阶段**：我以文字形式讲解概念，配合代码示例
2. **实践阶段**：你确认理解后，我编写代码并提交
3. **总结阶段**：我列出面试要点，你提问

### 代码规范

- 遵循模板项目已有的代码风格（ruff、mypy strict）
- 每个功能点独立提交（conventional commits）
- 测试与代码同步编写

### 交互方式

- 每章开始前我会概述要学什么
- 每节讲完我会问"有疑问吗？"再继续
- 你可以随时打断提问
- 如果某章内容你已经掌握，可以跳过

---

## 验证方式

- 每章结束后 `pixi run test` 通过
- 每章结束后 `pixi run lint` 和 `pixi run typecheck` 通过
- 最终项目：一个完整的带认证的 REST API，包含 CRUD、测试、Docker 部署
