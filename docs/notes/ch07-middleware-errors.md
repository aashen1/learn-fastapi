# 第 7 章：中间件与错误处理

## 概念讲解

### 7.1 中间件洋葱模型

中间件像洋葱一样层层包裹路由：

```
请求 → CORS中间件 → 计时中间件 → 路由处理函数 → 计时中间件 → CORS中间件 → 响应
```

每个中间件可以在请求到达路由**之前**和响应返回**之后**各执行一次逻辑。

### 7.2 CORS 中间件

**CORS**（Cross-Origin Resource Sharing）是浏览器的安全策略。当前端（`http://localhost:3000`）请求后端（`http://localhost:8000`）时，浏览器会阻止跨域请求，除非后端明确允许。

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # 允许的前端域名
    allow_credentials=True,                    # 允许携带 Cookie
    allow_methods=["*"],                       # 允许的 HTTP 方法
    allow_headers=["*"],                       # 允许的请求头
)
```

**注意**：CORS 是浏览器行为，Postman/curl 不受限制。

### 7.3 自定义中间件

```python
from starlette.middleware.base import BaseHTTPMiddleware

class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.perf_counter()
        response = await call_next(request)  # 调用下一个中间件/路由
        elapsed = time.perf_counter() - start
        response.headers["X-Process-Time"] = str(elapsed)
        return response
```

- `call_next(request)` 把请求传给下一层
- 可以在 `call_next` 前后各加逻辑

### 7.4 全局异常处理

```python
@app.exception_handler(AppException)
async def app_exception_handler(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
```

好处：
- **统一错误格式**：所有业务异常返回同样的 JSON 结构
- **避免泄露内部信息**：未捕获的异常不会返回堆栈跟踪
- **方便前端处理**：统一的错误格式便于前端统一拦截

### 7.5 自定义业务异常

```python
class AppException(Exception):
    def __init__(self, status_code=500, detail="Internal server error"):
        self.status_code = status_code
        self.detail = detail

class NotFoundError(AppException):
    def __init__(self, detail="Resource not found"):
        super().__init__(status_code=404, detail=detail)
```

在路由中使用：
```python
@router.get("/{item_id}")
async def get_item(item_id: int):
    item = await crud.get_item(db, item_id)
    if item is None:
        raise NotFoundError(detail="Item not found")
    return item
```

## 实践要点

### 中间件添加顺序

```python
# 先添加的 = 最外层（最先处理请求，最后处理响应）
app.add_middleware(TimingMiddleware)   # 外层：计时
app.add_middleware(CORSMiddleware, …)  # 内层：CORS
```

### 关键代码位置

- 自定义异常：`exceptions.py`
- 计时中间件：`middleware.py`
- 注册中间件和异常处理器：`app.py` 的 `create_app()`

## 面试要点

| 问题 | 答案 |
|------|------|
| 中间件执行顺序？ | 添加顺序即洋葱层顺序，先添加=最外层 |
| CORS 是什么？ | 浏览器跨域安全策略，不是服务器限制 |
| 全局异常处理器的好处？ | 统一错误格式、防止信息泄露、方便前端处理 |
| BaseHTTPMiddleware 的局限？ | 不支持流式响应（大文件上传/下载），需用纯 ASGI 中间件 |
