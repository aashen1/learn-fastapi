# 第 10 章：面试冲刺

## FastAPI 核心概念速答

### FastAPI vs Flask vs Django

| | FastAPI | Flask | Django |
|---|---|---|---|
| 类型 | 微框架 | 微框架 | 全栈框架 |
| 异步 | 原生 async | 需要扩展 | 3.1+ 支持 |
| API 文档 | 自动生成 | 需手动/扩展 | 需手动/扩展 |
| 性能 | 接近 Go/Node | 中等 | 中等 |
| 学习曲线 | 低 | 低 | 中高 |
| 适用场景 | API 服务 | 小型应用 | 全栈应用 |

### ASGI vs WSGI

| | WSGI | ASGI |
|---|---|---|
| 同步/异步 | 仅同步 | 同步 + 异步 |
| WebSocket | 不支持 | 支持 |
| 代表 | gunicorn | uvicorn |
| 协议 | 一问一答 | 全双工 |

### 自动文档生成原理

FastAPI 从类型注解和 Pydantic 模型生成 OpenAPI schema：
1. 路由装饰器 → 路径、方法
2. 函数参数类型注解 → 请求参数/请求体
3. `response_model` → 响应 schema
4. Pydantic `Field` → 约束和描述
5. `/docs` → Swagger UI，`/redoc` → ReDoc

---

## 项目架构讲解

### 分层架构

```
Router (路由层)     → 处理 HTTP 请求，参数校验，返回响应
  ↓
Dependency (依赖层) → 注入公共逻辑（数据库、认证、分页）
  ↓
CRUD (数据操作层)   → 执行数据库查询，不关心 HTTP
  ↓
Model (模型层)      → Pydantic Schema（校验）+ SQLAlchemy Model（存储）
```

### 目录结构

```
src/learn_fastapi/
├── app.py           # 应用入口、中间件、路由注册
├── config.py        # pydantic-settings 配置
├── dependencies.py  # 共享依赖（分页等）
├── exceptions.py    # 自定义异常 + 全局处理器
├── middleware.py    # 自定义中间件
├── auth/            # 认证模块
│   ├── jwt.py       # JWT 编解码
│   ├── password.py  # bcrypt 哈希
│   └── dependencies.py  # get_current_user
├── crud/            # 数据操作层
│   ├── items.py
│   └── users.py
├── db/              # 数据库层
│   ├── base.py      # DeclarativeBase
│   ├── engine.py    # engine + session + get_db
│   ├── models.py    # ItemModel ORM
│   └── user_model.py # UserModel ORM
├── models/          # Pydantic Schema
│   ├── item.py      # ItemCreate/Update/Response
│   └── user.py      # UserCreate/Response/Token
├── routers/         # 路由层
│   ├── items.py     # Item CRUD
│   ├── auth.py      # 注册/登录/当前用户
│   ├── upload.py    # 文件上传
│   └── ws.py        # WebSocket
└── core/            # 基础设施
    └── logging.py   # structlog 配置
```

---

## 常见面试题演练

### Q1: "如何实现认证？"

1. 用户注册：bcrypt 哈希密码 → 存入数据库
2. 用户登录：验证密码 → 生成 JWT（`{sub: username, exp: 30min}`）
3. 请求认证：`Authorization: Bearer <token>` → 解码 JWT → 查询用户
4. FastAPI 实现：`OAuth2PasswordBearer` + `Depends(get_current_user)`

### Q2: "如何处理数据库迁移？"

1. 开发环境：`Base.metadata.create_all()` 自动建表
2. 生产环境：Alembic 管理迁移
   - `alembic revision --autogenerate` 生成迁移脚本
   - `alembic upgrade head` 执行迁移
3. Pydantic Schema 和 SQLAlchemy Model 分离，各管各的

### Q3: "如何做错误处理？"

1. HTTP 异常：`raise HTTPException(status_code=404, detail="Not found")`
2. 自定义异常：`AppException` 层级 + `@app.exception_handler`
3. 统一错误格式：`{"detail": "error message"}`
4. 422 自动校验错误由 FastAPI 处理

### Q4: "FastAPI 的依赖注入怎么理解？"

1. `Depends()` 声明依赖，FastAPI 自动解析
2. 同一请求中相同依赖只执行一次（缓存）
3. 依赖可以嵌套（依赖依赖其他依赖）
4. 好处：可测试（`dependency_overrides`）、可复用、关注点分离

### Q5: "如何测试 FastAPI 应用？"

1. `TestClient(app)` 不走网络，直接调用 ASGI
2. `app.dependency_overrides[get_db] = override_get_db` 替换依赖
3. 测试隔离：每个测试创建/删除表
4. 测试认证：先注册/登录获取 token，再带 token 请求

### Q6: "FastAPI 的性能如何？"

1. 基于 Starlette（ASGI），性能接近 Go/Node
2. Pydantic v2 用 Rust 核心，校验速度 5-50 倍于 v1
3. 异步 I/O 不阻塞，高并发场景优势明显
4. 生产部署：gunicorn + uvicorn workers 多进程

### Q7: "Pydantic Schema 和 SQLAlchemy Model 为什么要分开？"

1. **职责不同**：Schema 负责校验/序列化，Model 负责数据库映射
2. **字段不同**：Schema 没有 `hashed_password`，Model 有
3. **约束不同**：Schema 有 `min_length`，Model 有 `String(100)`
4. **生命周期不同**：Schema 是请求级别的，Model 是持久化的

---

## 代码走读检查清单

- [ ] 能解释 `app.py` 中每个中间件和路由的作用
- [ ] 能画出请求从进入到响应的完整流程
- [ ] 能解释认证流程（注册→登录→访问受保护路由）
- [ ] 能解释 Pydantic Schema 和 SQLAlchemy Model 的区别
- [ ] 能解释依赖注入的工作原理
- [ ] 能解释测试中 `dependency_overrides` 的作用
- [ ] 能解释项目分层架构（Router → CRUD → Model）
