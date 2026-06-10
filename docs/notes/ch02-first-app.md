# 第 2 章：FastAPI 第一个应用

## 概念讲解

### 2.1 FastAPI 应用实例

```python
from fastapi import FastAPI

app = FastAPI(title="my-app", version="1.0.0")
```

`FastAPI()` 做了什么？
- 创建一个 ASGI 应用实例
- 初始化路由表、中间件栈、异常处理器
- 设置 OpenAPI 文档生成器

应用生命周期：
1. **Startup** —— lifespan 中的 yield 之前
2. **Handle Requests** —— 处理 HTTP 请求
3. **Shutdown** —— lifespan 中的 yield 之后

### 2.2 路由与路径操作

FastAPI 用装饰器将函数绑定到 HTTP 方法和路径：

```python
@app.get("/users")       # GET /users
@app.post("/users")      # POST /users
@app.put("/users/{id}")  # PUT /users/123
@app.delete("/users/{id}")  # DELETE /users/123
```

#### 路径参数 vs 查询参数

```python
@app.get("/items/{item_id}")        # item_id 是路径参数，在 URL 中
def get_item(item_id: int, q: str | None = None):  # q 是查询参数，在 ? 后面
    ...
# GET /items/42?q=search  →  item_id=42, q="search"
```

**规则**：
- 路径参数：URL 的一部分，**必填**
- 查询参数：`?key=value`，有默认值则可选
- 请求体：POST/PUT 的 JSON 数据，用 Pydantic 模型

#### 路径顺序很重要

```python
@app.get("/items/me")       # 必须在前
@app.get("/items/{item_id}") # 否则 "me" 会被当成 item_id
```

FastAPI 按定义顺序匹配路由，先匹配到的先处理。

### 2.3 请求体（Request Body）

用 Pydantic 模型定义请求体：

```python
from pydantic import BaseModel

class ItemCreate(BaseModel):
    name: str
    price: float

@app.post("/items/")
def create_item(item: ItemCreate):  # FastAPI 自动解析 JSON → ItemCreate
    return item
```

FastAPI 做了什么：
1. 读取请求的 JSON body
2. 用 Pydantic 校验和转换
3. 校验失败返回 **422 Unprocessable Entity** + 详细错误信息

422 是什么？——"你发的东西格式对了（是 JSON），但内容不合法（缺字段、类型错误等）"。

### 2.4 响应模型

```python
@app.post("/items/", response_model=ItemResponse)
def create_item(item: ItemCreate) -> dict:
    ...
```

`response_model` 的作用：
- **过滤字段**：只返回模型中定义的字段（如数据库模型有 `hashed_password`，响应模型没有，就不会泄露）
- **类型转换**：确保返回数据符合模型定义
- **文档生成**：OpenAPI 文档中的响应 schema

设置状态码：

```python
@app.post("/items/", status_code=201)  # 创建成功返回 201 而非 200
@app.delete("/items/{id}", status_code=204)  # 删除成功无返回体
```

### 2.5 APIRouter —— 路由模块化

当项目变大，把所有路由放在一个文件会很难维护。用 `APIRouter` 分模块：

```python
# routers/items.py
from fastapi import APIRouter

router = APIRouter(prefix="/items", tags=["items"])

@router.get("/")
def list_items(): ...

# app.py
from learn_fastapi.routers.items import router as items_router
app.include_router(items_router)
```

`prefix` 给所有路由加前缀，`tags` 在文档中分组。

## 实践要点

### 项目结构

```
src/learn_fastapi/
├── app.py               # FastAPI 应用实例 + 路由注册
├── routers/
│   ├── __init__.py
│   └── items.py         # Item CRUD 路由
├── models/
│   ├── __init__.py
│   └── item.py          # Item Pydantic 模型
├── config.py            # 配置
└── core/                # 日志等
```

### 关键代码位置

- 健康检查端点：`app.py` 中的 `/health`
- Item CRUD：`routers/items.py`
- Item 模型：`models/item.py`（ItemCreate / ItemUpdate / ItemResponse）

### 自动文档

启动开发服务器后访问：
- Swagger UI：http://localhost:8000/docs
- ReDoc：http://localhost:8000/redoc

## 面试要点

| 问题 | 答案 |
|------|------|
| FastAPI 自动文档怎么生成的？ | 从类型注解和 Pydantic 模型生成 OpenAPI schema |
| 路径参数和查询参数的区别？ | 路径参数在 URL 中（必填），查询参数在 ? 后面（可选） |
| 422 是什么意思？ | Unprocessable Entity——JSON 格式对但内容校验失败 |
| response_model 的作用？ | 过滤返回字段、类型转换、生成文档 schema |
| APIRouter 的好处？ | 模块化路由、prefix 前缀、tags 文档分组 |
