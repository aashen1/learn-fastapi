# 计划：将 FastAPI 项目改造为自包含交互式网页教程

## 概述

**核心理念**：教程本身就是"我教你怎么读我"——启动 `pixi run dev`，打开浏览器，首页就是教程入口。学习者通过浏览器内的交互式演示理解 API 行为，同时被指引去阅读项目源码。

**当前问题**：
- 项目代码完整但缺乏教学引导，初学者不知从何看起
- 学习计划（`fastapi-learning-plan.md`）很好，但与代码之间没有桥梁
- 现有 `/` 路径返回 404，没有首页

**改造方向**：
- 在 `/` 提供教程首页，列出所有章节
- 每个章节是一个网页，包含：概念讲解 → 交互式演示 → 源码指引 → DevTools 技巧 → 面试要点
- 交互式演示直接调用本项目的真实 API 端点，学习者所见即所得
- 不改变任何现有 API 端点，纯增量添加

---

## 架构设计

### 新增目录结构

```
src/learn_fastapi/
├── templates/                  # 新增：Jinja2 HTML 模板
│   ├── base.html              # 基础布局（导航栏、页脚、公共 CSS/JS）
│   ├── index.html             # 教程首页
│   └── chapters/              # 各章节页面
│       ├── ch01_primer.html
│       ├── ch02_first_app.html
│       ├── ch03_pydantic.html
│       ├── ch04_di.html
│       ├── ch05_database.html
│       ├── ch06_auth.html
│       ├── ch07_middleware.html
│       ├── ch08_testing.html
│       ├── ch09_advanced.html
│       └── ch10_interview.html
├── static/                    # 新增：静态资源
│   ├── tutorial.css           # 教程自定义样式
│   └── tutorial.js            # 交互式演示核心逻辑
├── tutorial/                  # 新增：教程路由包
│   ├── __init__.py
│   └── router.py              # 教程页面路由
└── ...（现有文件不变）
```

### 技术选型

| 选项 | 选择 | 理由 |
|------|------|------|
| 模板引擎 | Jinja2Templates | FastAPI 原生支持，需新增 `jinja2` 依赖 |
| CSS 框架 | Pico CSS（CDN） | 语义化 HTML，无需写 class，极简 |
| 代码高亮 | Prism.js（CDN） | 轻量，支持 Python/HTTP/Bash |
| 交互逻辑 | 原生 JS fetch() | 零依赖，学习者也能读懂 JS 代码 |
| 图标 | 无，用 Unicode 符号 | 避免额外依赖 |

### 新增依赖

仅需一个：`pixi add --feature prod --pypi jinja2`

### 路由设计

| 路径 | 页面 | 说明 |
|------|------|------|
| `GET /` | 教程首页 | 项目介绍 + 章节列表 + 快速开始 |
| `GET /tutorial/` | 章节索引 | 同首页的章节列表部分 |
| `GET /tutorial/ch1` | 第1章 | Python 前置知识 |
| `GET /tutorial/ch2` | 第2章 | 第一个 FastAPI 应用 |
| ... | ... | ... |
| `GET /tutorial/ch10` | 第10章 | 面试冲刺 |

现有 API 端点（`/health`, `/items/`, `/auth/`, `/upload/`, `/ws/echo`）完全不变。

### 交互式演示面板设计

每个演示面板包含三个区域：

```
┌─────────────────────────────────────────┐
│  Try It: 创建一个 Item                   │
├─────────────────────────────────────────┤
│  Request:                               │
│  POST /items/                           │
│  { "name": "Test Item", "price": 9.99 } │
│                                         │
│  [Send Request]                         │
├─────────────────────────────────────────┤
│  Response:                              │
│  201 Created                            │
│  { "id": 1, "name": "Test Item", ... }  │
├─────────────────────────────────────────┤
│  DevTools Tip: 打开浏览器开发者工具 →     │
│  Network 标签页，观察这次请求的完整细节    │
└─────────────────────────────────────────┘
```

JavaScript 核心函数：
- `apiCall(method, url, body, headers)` — 发起请求并展示结果
- `showResponse(container, response)` — 格式化显示响应
- `storeToken(token)` / `getToken()` — 管理 JWT（sessionStorage）

---

## 实现步骤

### Phase 1：基础设施搭建

**步骤 1.1**：添加 jinja2 依赖
```bash
pixi add --feature prod --pypi jinja2
```

**步骤 1.2**：创建目录结构
- `src/learn_fastapi/templates/`
- `src/learn_fastapi/templates/chapters/`
- `src/learn_fastapi/static/`

**步骤 1.3**：创建 `tutorial/router.py`
- 使用 `Jinja2Templates` 和 `StaticFiles`
- 定义所有教程页面路由
- 挂载静态文件

**步骤 1.4**：创建 `base.html` 基础模板
- 导航栏（章节切换）
- Pico CSS + Prism.js CDN 引入
- 自定义 CSS 引入
- 页脚（上一章/下一章）

**步骤 1.5**：创建 `static/tutorial.css`
- 演示面板样式
- 代码块样式增强
- DevTools 提示框样式
- 源码链接样式
- 面试要点卡片样式

**步骤 1.6**：创建 `static/tutorial.js`
- `apiCall()` 函数
- `showResponse()` / `showError()` 函数
- JWT token 管理
- 请求/响应格式化

**步骤 1.7**：在 `app.py` 中注册教程路由
- 引入 tutorial router
- 挂载 static files
- 确保 `/` 路径指向教程首页

### Phase 2：教程首页

**步骤 2.1**：创建 `index.html`
- Hero 区域：项目名称 + 一句话介绍
- 快速开始：3 步启动指引（pixi install → pixi run dev → 打开浏览器）
- 章节列表：10 章卡片，每章标题 + 一句话描述 + 对应 API 端点
- 学习建议：推荐学习路径

### Phase 3：核心章节页面（第 2-6 章）

这 5 章是 FastAPI 最核心的内容，优先实现。

**步骤 3.1**：第 2 章 — 第一个 FastAPI 应用 (`ch02_first_app.html`)
- 概念：路由、路径参数、查询参数、请求体、响应模型
- 演示：
  - GET /health（最简单的端点）
  - GET /items/?skip=0&limit=5（查询参数）
  - POST /items/（创建 item，观察请求体和响应）
  - GET /items/{id}（路径参数）
- 源码指引：`app.py`, `routers/items.py`, `models/item.py`
- DevTools：Network 标签页查看请求/响应

**步骤 3.2**：第 3 章 — Pydantic 深入 (`ch03_pydantic.html`)
- 概念：BaseModel、Field 校验、Create/Update/Response 分离、自定义验证器
- 演示：
  - 提交合法数据 → 201
  - 提交非法数据（name 为空、price 为负数）→ 422 + 查看校验错误详情
  - 提交 name 以数字开头 → 触发自定义验证器
- 源码指引：`models/item.py`, `models/user.py`
- DevTools：观察 422 响应的 `detail` 字段结构

**步骤 3.3**：第 4 章 — 依赖注入 (`ch04_di.html`)
- 概念：Depends()、数据库会话注入、分页参数、认证用户注入
- 演示：
  - 对比带/不带分页参数的 GET /items/ 请求
  - 观察 X-Process-Time 响应头（中间件也是依赖）
- 源码指引：`dependencies.py`, `auth/dependencies.py`, `db/engine.py`
- DevTools：查看响应头中的 X-Process-Time

**步骤 3.4**：第 5 章 — 数据库集成 (`ch05_database.html`)
- 概念：SQLAlchemy 2.0 异步 ORM、Model vs Schema、会话管理
- 演示：
  - 创建 item → 查询 item → 更新 item → 删除 item（完整 CRUD 流程）
  - 观察 SQLite 数据库文件的变化
- 源码指引：`db/engine.py`, `db/models.py`, `db/user_model.py`, `crud/items.py`
- DevTools：对比请求体（Pydantic Schema）和响应体（ORM → Schema 转换）

**步骤 3.5**：第 6 章 — 认证与授权 (`ch06_auth.html`)
- 概念：JWT 原理、OAuth2 Password Flow、密码哈希
- 演示（完整认证流程，一键式）：
  1. 注册用户 → 观察密码被哈希
  2. 登录获取 JWT → 观察 token 结构（Header.Payload.Signature）
  3. 用 token 访问 /auth/me → 观察请求头 Authorization
  4. 用错误 token 访问 → 401
- 源码指引：`auth/jwt.py`, `auth/password.py`, `auth/dependencies.py`, `routers/auth.py`
- DevTools：查看 Authorization 请求头、解码 JWT payload

### Phase 4：补充章节（第 1、7-10 章）

**步骤 4.1**：第 1 章 — Python 前置知识 (`ch01_primer.html`)
- 类型注解、装饰器、async/await、Pydantic 入门
- 纯概念讲解 + 代码示例，无交互演示（不涉及 API 调用）
- 源码指引：项目中使用这些概念的具体位置

**步骤 4.2**：第 7 章 — 中间件与错误处理 (`ch07_middleware.html`)
- 演示：观察 X-Process-Time 响应头、触发 404/409/422 错误
- 源码指引：`middleware.py`, `exceptions.py`

**步骤 4.3**：第 8 章 — 测试 (`ch08_testing.html`)
- 概念讲解 + 源码走读（测试不通过网页交互演示）
- 源码指引：`tests/conftest.py`, `tests/test_items.py`, `tests/test_auth.py`

**步骤 4.4**：第 9 章 — 进阶主题 (`ch09_advanced.html`)
- 演示：文件上传（选择文件 → 上传 → 查看响应）、WebSocket（连接 → 发消息 → 收到回声）
- 源码指引：`routers/upload.py`, `routers/ws.py`

**步骤 4.5**：第 10 章 — 面试冲刺 (`ch10_interview.html`)
- 问答形式：问题 → 点击展开答案 + 对应源码链接
- 覆盖学习计划中所有面试要点

---

## 章节内容与 API 端点映射

| 章节 | 涉及的 API 端点 | 核心源码文件 |
|------|----------------|-------------|
| Ch1 前置知识 | 无（纯概念） | 项目中各概念的实例位置 |
| Ch2 第一个应用 | GET /health, GET/POST /items/ | app.py, routers/items.py |
| Ch3 Pydantic | POST /items/（触发422） | models/item.py, models/user.py |
| Ch4 依赖注入 | GET /items/?skip=&limit= | dependencies.py, db/engine.py |
| Ch5 数据库 | 完整 CRUD | db/*, crud/* |
| Ch6 认证 | POST /auth/register, /auth/token, GET /auth/me | auth/*, routers/auth.py |
| Ch7 中间件 | 任意请求 + 错误触发 | middleware.py, exceptions.py |
| Ch8 测试 | 无（走读测试代码） | tests/* |
| Ch9 进阶 | POST /upload/, WS /ws/echo | routers/upload.py, routers/ws.py |
| Ch10 面试 | 全部 | 全部 |

---

## 关键设计决策

1. **不改变现有 API**：教程路由独立于 API 路由，纯增量
2. **CDN 加载 CSS/JS 框架**：无需构建步骤，`pixi run dev` 即可使用
3. **JWT 存储在 sessionStorage**：教程页面间共享认证状态，关闭浏览器自动清除
4. **每个章节页面自包含**：可以单独访问，不必按顺序
5. **源码链接使用 file:// 协议**：方便在 IDE 中直接跳转（如果浏览器支持）
6. **教程内容用中文**：与学习计划一致，面向中文学习者

---

## 难度评估

| 部分 | 难度 | 工作量 |
|------|------|--------|
| 基础设施（模板/路由/静态文件） | 低 | 框架搭建约 30 分钟 |
| base.html + CSS/JS | 中 | 样式和交互逻辑约 1-2 小时 |
| 教程首页 | 低 | 约 30 分钟 |
| 每个章节页面 | 中 | 每章约 1-2 小时（内容撰写 + 交互演示） |
| 交互式演示 JS | 中高 | 认证流程演示最复杂，约 1-2 小时 |
| **总计** | **中等** | **约 15-20 小时** |

**最大风险**：内容撰写工作量大。建议分阶段交付，Phase 1-2 先跑通骨架，Phase 3 逐章填充。

---

## 验证方式

1. `pixi run dev` 启动后，访问 `http://localhost:8000/` 看到教程首页
2. 点击章节链接进入各章节页面
3. 交互式演示面板能成功调用 API 并展示结果
4. 认证流程演示：注册 → 登录 → 获取 token → 访问受保护端点
5. WebSocket 演示：连接 → 发消息 → 收到回声
6. `pixi run test` 仍然通过（不破坏现有测试）
7. `pixi run lint` 和 `pixi run typecheck` 通过
