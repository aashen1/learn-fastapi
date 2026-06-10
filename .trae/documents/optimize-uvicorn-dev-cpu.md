# 优化 uvicorn dev server 高 CPU 占用

## 问题分析

当前 `pixi run dev` 启动命令为：

```
uvicorn learn_fastapi.app:app --reload
```

CPU 占用 57% 且持续运行，**根本原因是 `--reload` 默认监听整个 CWD（项目根目录）**，导致：

### 1. 监听了 `.pixi/` 目录（主因）

`.pixi/` 包含完整的 Python 环境和数千个文件。watchfiles（uvicorn 的文件监听后端）会递归监控所有这些文件的变化，持续消耗大量 CPU 进行 inotify 轮询。

### 2. SQLite 数据库文件触发重载循环

默认数据库路径为 `sqlite+aiosqlite:///./learn_fastapi.db`，即项目根目录下的 `learn_fastapi.db`。每次请求写入数据库 → 文件变化 → 触发 reload → 重启后 lifespan 又写数据库 → 再次触发 reload，形成**重载循环**。

### 3. `__main__.py` 硬编码 `reload=True`

`__main__.py` 中 `uvicorn.run(..., reload=True)` 硬编码了 reload，而 Dockerfile 生产环境使用 `python -m learn_fastapi` 调用的正是这个入口，生产环境不应启用 reload。

## 当前状态

| 文件 | 现状 | 问题 |
|------|------|------|
| [pixi.toml:24](file:///home/eetaa/learn/fastapi/learn-fastapi/pixi.toml#L24) | `dev = "uvicorn learn_fastapi.app:app --reload"` | 未指定 `--reload-dir`，监听整个 CWD |
| [__main__.py:14](file:///home/eetaa/learn/fastapi/learn-fastapi/src/learn_fastapi/__main__.py#L14) | `uvicorn.run("learn_fastapi.app:app", reload=True, ...)` | 硬编码 reload=True，生产环境也会启用 |
| [engine.py:23](file:///home/eetaa/learn/fastapi/learn-fastapi/src/learn_fastapi/db/engine.py#L23) | `sqlite+aiosqlite:///./learn_fastapi.db` | DB 文件在项目根目录，被 reload 监听覆盖 |
| [Dockerfile:37](file:///home/eetaa/learn/fastapi/learn-fastapi/Dockerfile#L37) | `CMD [ "python", "-m", "learn_fastapi" ]` | 生产环境会调用硬编码 reload 的 `__main__.py` |

## 修改方案

### 修改 1: pixi.toml — 限定 reload 监听范围

```toml
# 修改前
dev = "uvicorn learn_fastapi.app:app --reload"

# 修改后
dev = "uvicorn learn_fastapi.app:app --reload --reload-dir src/learn_fastapi"
```

只监听 `src/learn_fastapi` 目录，避免监控 `.pixi/`、`.git/`、数据库文件等。这是最关键的改动，预计可将 CPU 从 57% 降到 < 1%。

### 修改 2: __main__.py — 根据环境决定是否 reload

```python
# 修改前
def main() -> None:
    uvicorn.run("learn_fastapi.app:app", reload=True, host="0.0.0.0", port=8000)

# 修改后
def main() -> None:
    settings = get_settings()
    uvicorn.run(
        "learn_fastapi.app:app",
        reload=settings.app_env == "development",
        reload_dir=["src/learn_fastapi"] if settings.app_env == "development" else None,
        host="0.0.0.0",
        port=8000,
    )
```

生产环境 `app_env != "development"` 时自动关闭 reload，Dockerfile 无需改动。

### 修改 3: engine.py — 将 SQLite 数据库放到项目根目录之外（可选）

当前默认路径 `./learn_fastapi.db` 在项目根目录，会被 reload 监听覆盖。但修改 1 已经通过 `--reload-dir` 限定了监听范围，数据库文件不再被监听，因此**此修改为可选**。

如果仍希望更规范，可改为 `sqlite+aiosqlite:///./data/learn_fastapi.db`，但需要额外确保 `data/` 目录存在，改动较大，建议暂不修改。

## 不修改的内容

- **Dockerfile**: 修改 2 解决了生产环境 reload 问题，Dockerfile 无需改动
- **数据库路径**: 修改 1 已解决监听问题，暂不调整
- **uvicorn 版本/配置**: 当前版本 0.49.x 支持 `--reload-dir`，无需升级

## 验证步骤

1. 重启 dev server: `pixi run dev`
2. 观察 CPU: `top -bn1 | grep uvicorn`，应从 ~57% 降到 < 1%
3. 验证 reload 仍生效: 修改 `src/learn_fastapi/app.py` 中的任意内容，确认服务器自动重载
4. 验证生产模式: `APP_ENV=production pixi run python -m learn_fastapi`，确认 reload 未启用
