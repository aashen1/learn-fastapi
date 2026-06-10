# 第 0 章：项目准备

## 概念讲解

### ASGI vs WSGI

Web 服务器需要一个"协议"来和 Python 应用通信：

| | WSGI | ASGI |
|---|---|---|
| 全称 | Web Server Gateway Interface | Asynchronous Server Gateway Interface |
| 同步/异步 | 只支持同步 | 支持同步和异步 |
| 通信模型 | 请求→响应（一问一答） | 请求→响应 + WebSocket + 长连接 |
| 代表框架 | Flask, Django(传统) | FastAPI, Django(异步), Starlette |
| 代表服务器 | gunicorn, uWSGI | uvicorn, hypercorn, daphne |

**简单理解**：WSGI 是"单线程电话"——一个接线员一次只能接一个电话；ASGI 是"多线程电话"——接线员可以在等对方说话时同时处理其他电话。

FastAPI 基于 Starlette（ASGI 框架），所以必须用 ASGI 服务器来运行。

### 为什么用 uvicorn？

uvicorn 是目前最流行的 ASGI 服务器，特点是：
- 基于 uvloop（极速异步事件循环）和 httptools（快速 HTTP 解析）
- 开发时用 `uvicorn app:app --reload` 自动重载
- 生产时用 `gunicorn -k uvicorn.workers.UvicornWorker` 多进程部署

### pixi 的 feature 机制

项目有两个"feature"：
- **prod**：生产依赖（FastAPI、uvicorn、pydantic-settings、structlog）
- **dev**：开发工具（ruff、mypy、pytest 等）

default 环境组合了 dev + prod，所以开发时什么都有；Docker 部署时只用 prod，保持镜像精简。

## 实践要点

### 项目初始化

```bash
# 1. 初始化模板（替换占位符名称）
bash scripts/init.sh learn-fastapi "Learning FastAPI"

# 2. 添加 FastAPI 相关依赖
pixi add --feature prod --pypi fastapi
pixi add --feature prod --pypi uvicorn
pixi add --feature dev --pypi httpx
```

### 应用入口

核心文件是 `src/learn_fastapi/app.py`：

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动和关闭时的逻辑"""
    # startup: 配置日志等
    yield
    # shutdown: 清理资源等

def create_app() -> FastAPI:
    """应用工厂函数"""
    app = FastAPI(title="learn-fastapi", lifespan=lifespan)
    return app

app = create_app()
```

### 启动方式

```bash
# 方式 1：pixi 任务（推荐）
pixi run dev

# 方式 2：直接运行模块
python -m learn_fastapi
```

## 面试要点

| 问题 | 答案 |
|------|------|
| WSGI 和 ASGI 的区别？ | WSGI 只支持同步请求-响应；ASGI 额外支持异步、WebSocket、长连接 |
| FastAPI 必须用 ASGI 服务器吗？ | 是的，FastAPI 基于 Starlette（ASGI 框架），不能用 WSGI 服务器 |
| uvicorn 和 gunicorn 的关系？ | 开发用 uvicorn，生产用 gunicorn + uvicorn workers（多进程） |
| lifespan 是什么？ | FastAPI 的生命周期管理器，处理 startup/shutdown 事件 |
