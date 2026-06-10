# FastAPI 教程优化计划书

> 目标：让仅有基本 Python 知识的新手，通过本教程达到可以在简历上写"熟悉 FastAPI"的程度。

## 当前状态分析

### 项目结构

```
src/learn_fastapi/
├── app.py                    # 应用工厂 (create_app)
├── config.py                 # pydantic-settings 配置
├── dependencies.py           # PaginationParams 依赖
├── middleware.py              # TimingMiddleware
├── exceptions.py              # AppException 层级
├── core/logging.py            # structlog 日志
├── models/item.py             # ItemCreate/Update/Response
├── models/user.py             # UserCreate/Response
├── db/base.py                 # 声明式基类
├── db/engine.py               # 异步引擎 + get_db()
├── db/models.py               # ItemModel (ORM)
├── db/user_model.py           # UserModel (ORM)
├── crud/items.py              # Item CRUD
├── crud/users.py              # User CRUD
├── auth/jwt.py                # JWT 创建/验证
├── auth/password.py           # bcrypt 哈希
├── auth/dependencies.py       # get_current_user
├── routers/items.py           # Item CRUD 端点
├── routers/auth.py            # 注册/登录/me
├── routers/upload.py          # 文件上传
├── routers/ws.py              # WebSocket echo
├── tutorial/router.py         # 教程路由 + 章节定义
├── templates/base.html        # 基础布局
├── templates/index.html       # 教程首页
├── templates/chapters/        # 10 个章节模板
├── static/tutorial.css        # 教程样式
├── static/tutorial.js         # 交互 JS
└── static/docs_theme.css      # Swagger/ReDoc 暗色主题
```

### 已识别的问题（按严重程度排序）

#### P0 — 致命问题（直接劝退新手）

1. **缺少"什么是 API"的铺垫** — 教程直接讲 FastAPI，但新手可能连 HTTP 方法、REST、JSON、API 是什么都不知道。这是最大的认知鸿沟。

#### P1 — 严重问题（影响学习效果）

1. **Ch1 信息过载** — 一章塞了类型注解、装饰器、async/await、Pydantic 四大主题。新手看完会懵，而且 Pydantic 在 Ch3 又重复了。
2. **章节顺序错位** — Ch4（依赖注入）大量使用 `get_db`、数据库会话的例子，但数据库在 Ch5 才讲。新手会问"get\_db 是什么？还没学过啊！"
3. **没有项目全景图** — 新手不知道各模块如何协作，缺少一张"地图"。

#### P2 — 中等问题（影响体验）

1. **Demo 面板风格不统一** — Ch2 用旧版面板（无 Headers 折叠区），Ch3+ 用新版。按钮文字中英混杂（"Send Request" vs "发送请求"）。
2. **源码链接全部失效** — 大量 `href="#"` 或 `onclick="return false"`，点击无反应。
3. **Ch10 面试题章节引用错误** — CORS 问题引用 Ch2，实际在 Ch7；中间件引用 Ch2，实际在 Ch7；认证引用 Ch2，实际在 Ch6。

#### P3 — 次要问题

1. **标题风格不统一** — "CH3. Pydantic 深入" vs "1. 类型注解"，中英混搭。
2. **Ch2 一次讲太多** — 应用工厂、lifespan、路由、路径参数、查询参数、请求体、响应模型、状态码，信息密度过高。
3. **Callout 标题全英文** — "DevTools Tip"、"Source Code"、"Interview Point"，对中文新手不友好。

***

## 优化方案

### 章节重组方案

调整后的章节结构：

| 新编号  | 新标题            | 内容来源                         | 变化说明                                  |
| ---- | -------------- | ---------------------------- | ------------------------------------- |
| Ch0  | Web API 基础     | **新增**                       | HTTP/REST/JSON/API 概念，项目全景图           |
| Ch1  | Python 核心特性    | 原 Ch1 拆分                     | 类型注解 + 装饰器 + async/await（去掉 Pydantic） |
| Ch2  | 第一个 FastAPI 应用 | 原 Ch2                        | 微调，拆分 lifespan 到附录提示                  |
| Ch3  | Pydantic 数据校验  | 原 Ch1 Pydantic 部分 + 原 Ch3 合并 | 去重，统一                                 |
| Ch4  | 数据库集成          | 原 Ch5                        | 提前到 DI 之前                             |
| Ch5  | 依赖注入           | 原 Ch4                        | 移到数据库之后，可使用数据库例子                      |
| Ch6  | 认证与授权          | 原 Ch6                        | 不变                                    |
| Ch7  | 中间件与错误处理       | 原 Ch7                        | 不变                                    |
| Ch8  | 测试             | 原 Ch8                        | 不变                                    |
| Ch9  | 进阶主题           | 原 Ch9                        | 不变                                    |
| Ch10 | 面试冲刺           | 原 Ch10                       | 修复引用错误                                |

***

### 详细改动清单

***

#### Step 1: P0 — 新增 Ch0 "Web API 基础"

**文件**: `src/learn_fastapi/templates/chapters/ch00_api_basics.html` (新建)

**内容规划**:

1. **什么是 API** — 用餐厅点餐类比：菜单=API，服务员=服务器，厨房=后端逻辑
2. **HTTP 协议基础** — 请求（方法+URL+Header+Body）和响应（状态码+Header+Body）的结构
3. **HTTP 方法与 CRUD 对应** — GET=读、POST=创建、PUT=更新、DELETE=删除
4. **REST 约定** — 资源命名、URL 设计、状态码含义（200/201/204/400/401/404/422/500）
5. **JSON 格式** — 键值对、数组、嵌套，Python dict/list 与 JSON 的对应
6. **项目全景图** — 一张架构图：Client → FastAPI → Router → CRUD → DB，标注每个模块对应的源码文件
7. **本项目的 API 端点一览** — /health, /items/, /auth/\*, /upload/, /ws/echo

**路由改动**: `src/learn_fastapi/tutorial/router.py` — CHAPTERS 列表头部插入 ch0 条目

**首页改动**: `src/learn_fastapi/templates/index.html` — 章节卡片增加 ch0 描述

***

#### Step 2: P1 — 重构 Ch1 "Python 核心特性"

**文件**: `src/learn_fastapi/templates/chapters/ch01_primer.html` (修改)

**改动**:

* 保留：类型注解（1.1-1.4）、装饰器（2.1-2.3）、async/await（3.1-3.3）

* **删除**：第 4 节"Pydantic 入门"（移到 Ch3 合并）

* 调整面试要点：去掉 Pydantic 相关题目（已移至 Ch3）

* 修改开头引导语，说明"本章只讲 FastAPI 依赖的 Python 特性，Pydantic 在 Ch3 专门讲"

***

#### Step 3: P1 — 重写 Ch3 "Pydantic 数据校验"

**文件**: `src/learn_fastapi/templates/chapters/ch03_pydantic.html` (修改)

**改动**:

* 合并原 Ch1 第 4 节的 Pydantic 入门内容（BaseModel、Field 基础）到 Ch3 开头作为"3.1 Pydantic 入门"

* 原有内容重新编号：3.2 模型设计模式、3.3 字段校验、3.4 序列化控制、3.5 pydantic-settings

* 面试要点合并两处

* 去除与原 Ch1 重复的内容

***

#### Step 4: P1 — 调整章节顺序（Ch4↔Ch5 互换）

**文件**: `src/learn_fastapi/tutorial/router.py`

**改动**: CHAPTERS 列表中交换 ch4 和 ch5 的位置

```python
# 修改前
{"id": "ch4", "title": "依赖注入", ...},
{"id": "ch5", "title": "数据库集成", ...},

# 修改后
{"id": "ch4", "title": "数据库集成", ...},
{"id": "ch5", "title": "依赖注入", ...},
```

**文件重命名与内容互换**:

将两个模板文件互换内容，并重命名使 id 与文件名一致：

1. 将 `ch04_di.html` 的内容（依赖注入）临时保存
2. 将 `ch05_database.html` 的内容（数据库集成）写入 `ch04_database.html`
3. 将步骤 1 保存的依赖注入内容写入 `ch05_di.html`
4. 将旧文件 `ch04_di.html` 和 `ch05_database.html` 移入 `.trashbin/`

router.py 中保持 id 与模板文件名一致：

```python
{"id": "ch4", "title": "数据库集成", "template": "chapters/ch04_database.html"},
{"id": "ch5", "title": "依赖注入", "template": "chapters/ch05_di.html"},
```

**依赖注入章节内容调整**:

* 原 Ch4 中大量使用 `get_db` 的例子现在可以保留，因为数据库已在 Ch4 讲过

* 添加一段说明："我们在上一章已经学习了数据库集成和 get\_db()，现在来看看依赖注入如何让这些代码更优雅"

* 调整代码示例的引用顺序

**数据库集成章节内容调整**:

* 数据库章节提到"依赖注入"的地方需要调整，因为 DI 还没讲

* `get_db()` 先作为"FastAPI 提供的机制"简单介绍，不深入 DI 原理

* 添加提示："get\_db() 使用了 FastAPI 的依赖注入机制，下一章会详细讲解"

***

#### Step 5: P1 — 新增项目全景图

**文件**: `src/learn_fastapi/templates/chapters/ch00_api_basics.html` (在 Step 1 中一并完成)

**内容**: 使用 ASCII 图 + 源码文件标注的架构总览

```
浏览器/客户端
    │ HTTP 请求
    ▼
┌─────────────────────────────────────┐
│  FastAPI 应用 (app.py)              │
│  ┌─────────┐  ┌──────────────────┐  │
│  │ 中间件栈  │  │ 异常处理器       │  │
│  │ middleware.py │ exceptions.py   │  │
│  └────┬────┘  └──────┬───────────┘  │
│       ▼              ▼               │
│  ┌──────────────────────────────┐    │
│  │  路由 (routers/)             │    │
│  │  items.py  auth.py  ...      │    │
│  └──────────┬───────────────────┘    │
│             ▼                         │
│  ┌──────────────────────────────┐    │
│  │  依赖注入 (Depends)          │    │
│  │  dependencies.py  auth/      │    │
│  └──────────┬───────────────────┘    │
│             ▼                         │
│  ┌──────────────────────────────┐    │
│  │  CRUD 操作 (crud/)           │    │
│  │  items.py  users.py          │    │
│  └──────────┬───────────────────┘    │
│             ▼                         │
│  ┌──────────────────────────────┐    │
│  │  数据模型                     │    │
│  │  Pydantic (models/)  ORM (db/)│   │
│  └──────────┬───────────────────┘    │
│             ▼                         │
│  ┌──────────────────────────────┐    │
│  │  数据库 (SQLite/PostgreSQL)   │    │
│  └──────────────────────────────┘    │
└─────────────────────────────────────┘
```

***

#### Step 6: P2 — 统一 Demo 面板风格

**文件**: `src/learn_fastapi/templates/chapters/ch02_first_app.html` (修改)

**改动**: 将 Ch2 的 4 个 Demo 面板从旧版格式升级为新版格式（添加 Headers 折叠区、统一按钮语言为中文）

旧版格式：

```html
<div class="demo-response-status" id="demo-health-status"></div>
<pre class="demo-response-body" id="demo-health-body"></pre>
```

新版格式（与 Ch3+ 一致）：

```html
<div class="demo-response-label">Response <span class="demo-response-status">---</span></div>
<pre class="demo-response-body">Click "发送请求" to see the response</pre>
<details class="demo-response-headers">
  <summary>Response Headers</summary>
  <pre class="demo-response-headers-content"></pre>
</details>
```

同时需要修改 `tutorial.js` 中的 `apiCall()` 函数调用方式，Ch2 的 Demo 使用了不同的 DOM 结构和调用方式。

**按钮语言统一**: 所有 Demo 面板按钮统一为中文"发送请求"（Ch3-Ch9 中的 "Send Request" → "发送请求"）

**涉及文件**:

* `ch02_first_app.html` — 重写 4 个 Demo 面板

* `ch03_pydantic.html` — "Send Request" → "发送请求"

* `ch04_di.html`（新内容：数据库集成）— 确保使用新版面板

* `ch05_database.html`（新内容：依赖注入）— 确保使用新版面板

* `ch06_auth.html` — "Send Request" → "发送请求"

* `ch07_middleware.html` — "Send Request" → "发送请求"

* `ch08_testing.html` — 无 Demo 面板

* `ch09_advanced.html` — "Upload" → "上传"，"Connect/Disconnect/Send" → "连接/断开/发送"

***

#### Step 7: P2 — 修复源码链接

**当前问题**: 大量链接使用 `href="#"` 或 `onclick="return false"`，无法点击。

**修复方案**: 将所有源码链接改为可用的相对路径。由于项目没有在线源码浏览，链接指向 GitHub 风格的路径，使用 `title` 属性提示用户在 IDE 中查看。

**实际做法**: 将 `href="#"` 改为 `href="javascript:void(0)"` 并添加 `title="在 IDE 中打开: src/learn_fastapi/xxx"`，或者更好的方案——添加一个 `data-source` 属性，CSS 中显示文件路径。

**更实用的方案**: 将源码链接改为纯文本标注 + 复制功能，因为项目没有在线代码浏览：

```html
<!-- 修改前 -->
<a class="source-link" href="#" onclick="return false">src/learn_fastapi/models/item.py</a>

<!-- 修改后 -->
<span class="source-link" title="在 IDE 中打开此文件">src/learn_fastapi/models/item.py</span>
```

**涉及文件**: 所有章节模板中的 `source-link` 链接

***

#### Step 8: P2 — 修复 Ch10 章节引用

**文件**: `src/learn_fastapi/templates/chapters/ch10_interview.html` (修改)

**具体修正**:

| 题目                   | 当前引用 | 正确引用        |
| -------------------- | ---- | ----------- |
| Q3 自动文档生成            | Ch2  | Ch2 ✓（无需修改） |
| Q4 如何实现认证            | Ch6  | Ch6 ✓（无需修改） |
| Q6 如何做错误处理           | Ch2  | Ch7         |
| Q7 依赖注入              | Ch2  | Ch5（调整后）    |
| Q8 如何测试              | Ch2  | Ch8         |
| Q10 JWT 优缺点          | Ch6  | Ch6 ✓（无需修改） |
| Q11 中间件执行顺序          | Ch2  | Ch7         |
| Q12 CORS             | Ch2  | Ch7         |
| Q13 async def vs def | Ch1  | Ch1 ✓（无需修改） |
| Q14 部署               | Ch9  | Ch9 ✓（无需修改） |

***

#### Step 9: P3 — 统一标题风格

**涉及文件**: 所有章节模板

**规范**:

* 一级标题（`<h1>`）：中文，如"Python 核心特性"

* 二级标题（`<h2>`）：中文 + 编号，如"1. 类型注解"

* 三级标题（`<h3>`）：中文，如"基本类型注解"

* 页面 title：统一格式 "ChX. 标题 — Learn FastAPI"

**具体修改**:

* Ch3: `<h1>CH3. Pydantic 深入</h1>` → `<h1>Pydantic 数据校验</h1>`

* Ch4: `<h1>CH4. 依赖注入 (Dependency Injection)</h1>` → `<h1>依赖注入</h1>`

* Ch5: `<h1>CH5. 数据库集成</h1>` → `<h1>数据库集成</h1>`（内容互换后保持）

* Ch7: `<h1>CH7. 中间件与错误处理</h1>` → `<h1>中间件与错误处理</h1>`

* Ch8: `<h1>CH8. 测试</h1>` → `<h1>测试</h1>`

* Ch9: `<h1>CH9. 进阶主题</h1>` → `<h1>进阶主题</h1>`

* Ch10: `<h1>CH10. 面试冲刺</h1>` → `<h1>面试冲刺</h1>`

***

#### Step 10: P3 — Callout 标题中文化

**文件**: `src/learn_fastapi/static/tutorial.css` (修改)

**改动**: CSS `::before` content 改为中文

```css
/* 修改前 */
.callout-devtools::before { content: "DevTools Tip"; }
.callout-source::before { content: "Source Code"; }
.callout-interview::before { content: "Interview Point"; }
.callout-warning::before { content: "Warning"; }

/* 修改后 — 中英双语 */
.callout-devtools::before { content: "开发者工具提示 DevTools Tip"; }
.callout-source::before { content: "源码参考 Source Code"; }
.callout-interview::before { content: "面试要点 Interview Point"; }
.callout-warning::before { content: "注意 Warning"; }
```

***

#### Step 11: 首页更新

**文件**: `src/learn_fastapi/templates/index.html` (修改)

**改动**:

1. Hero 区域文案优化，更明确教程目标
2. 新增"项目架构一览"段落（简化版全景图）
3. 章节卡片增加 Ch0 描述
4. 章节卡片描述更新（反映章节顺序调整）

***

#### Step 12: 侧边栏更新

**文件**: `src/learn_fastapi/tutorial/router.py` (修改)

**改动**: CHAPTERS 列表完整更新，反映新的章节顺序和标题

***

## 执行顺序

按依赖关系排序：

1. **Step 1**: 新增 Ch0 模板文件
2. **Step 12**: 更新 router.py（CHAPTERS 列表 + 路由映射）— 这一步让 Ch0 可访问
3. **Step 2**: 重构 Ch1（删除 Pydantic 部分）
4. **Step 3**: 重写 Ch3（合并 Pydantic 入门）
5. **Step 4**: 交换 Ch4/Ch5 内容和路由映射
6. **Step 5**: 在 Ch0 中添加项目全景图（Step 1 中一并完成）
7. **Step 6**: 统一 Demo 面板风格 + 按钮语言
8. **Step 7**: 修复源码链接
9. **Step 8**: 修复 Ch10 引用
10. **Step 9**: 统一标题风格
11. **Step 10**: Callout 标题中文化
12. **Step 11**: 首页更新

## 验证步骤

每步完成后：

1. 刷新浏览器确认页面正常渲染
2. 检查侧边栏导航正确高亮
3. 测试 Demo 面板交互功能
4. 验证前后章节导航链接正确
5. 检查暗色模式下样式正常

全部完成后：

1. 逐页浏览所有 11 个章节
2. 测试所有 Demo 面板的"发送请求"功能
3. 验证 WebSocket Demo
4. 验证认证流程 Demo（注册→登录→访问/me）
5. 检查所有源码链接可点击/显示路径
6. 检查 Ch10 所有引用链接正确

## 假设与决策

1. **重命名模板文件** — Ch4/Ch5 互换时，直接创建新文件名并移除旧文件，保持 id 与文件名一致
2. **源码链接改为 span** — 因为项目没有在线代码浏览服务，将无效的 `<a>` 改为 `<span>` 更诚实
3. **Ch0 不设交互 Demo** — 概念介绍章节，纯阅读
4. **保留英文术语** — HTTP、REST、JSON、API、CRUD 等专业术语保持英文，但解释用中文
5. **Ch2 不拆分** — 虽然信息密度高，但拆分会打断"第一个应用"的连贯性，通过优化排版和添加更多小标题来改善
6. **Callout 双语显示** — 中文在前英文在后，兼顾中文新手和英文术语记忆

