# 第 9 章：进阶主题

## 概念讲解

### 9.1 文件上传

FastAPI 用 `UploadFile` 处理文件上传：

```python
from fastapi import UploadFile

@router.post("/upload")
async def upload_file(file: UploadFile):
    content = await file.read()  # 读取文件内容
    return {"filename": file.filename, "size": len(content)}
```

`UploadFile` 特性：
- 底层是 `SpooledTemporaryFile`：文件 < 2MB 在内存，超过则写磁盘
- 提供 `read()`, `write()`, `seek()`, `close()` 等方法
- `file.filename` 获取原始文件名
- `file.content_type` 获取 MIME 类型

**大文件流式处理**（避免一次性读入内存）：

```python
@router.post("/upload/large")
async def upload_large(file: UploadFile):
    async with aiofiles.open(f"uploads/{file.filename}", "wb") as f:
        while chunk := await file.read(1024 * 1024):  # 1MB chunks
            await f.write(chunk)
```

### 9.2 WebSocket

WebSocket 是独立于 HTTP 的协议，支持全双工通信：

```python
from fastapi import WebSocket

@router.websocket("/ws/echo")
async def websocket_echo(websocket: WebSocket):
    await websocket.accept()       # 建立连接
    while True:
        data = await websocket.receive_text()  # 接收消息
        await websocket.send_text(f"Echo: {data}")  # 发送消息
```

HTTP vs WebSocket：
| | HTTP | WebSocket |
|---|---|---|
| 通信模式 | 请求-响应 | 全双工 |
| 连接 | 短连接 | 持久连接 |
| 适用场景 | API 调用 | 聊天、实时通知 |
| 协议 | HTTP/1.1, HTTP/2 | ws://, wss:// |

### 9.3 Background Tasks

适合轻量级异步任务（发邮件、日志记录）：

```python
from fastapi import BackgroundTasks

@router.post("/send-notification")
async def send_notification(background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, "user@example.com", "Hello")
    return {"message": "Notification queued"}
```

**BackgroundTasks vs Celery**：
- BackgroundTasks：轻量，适合简单任务，随应用进程运行
- Celery：重量级，适合耗时任务，独立 worker 进程，支持重试和监控

### 9.4 部署

**Docker 部署**（已有 Dockerfile，需适配 FastAPI）：

```dockerfile
# 生产环境入口
CMD ["uvicorn", "learn_fastapi.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

**多 worker 部署**：
```bash
gunicorn -k uvicorn.workers.UvicornWorker -w 4 learn_fastapi.app:app
```

- `-w 4`：4 个 worker 进程
- 每个 worker 是独立的 uvicorn 实例
- 适合多核 CPU

## 实践要点

### 关键代码位置

- 文件上传：`routers/upload.py`
- WebSocket：`routers/ws.py`

### 注意事项

- 文件上传需要 `python-multipart` 依赖
- WebSocket 不走 HTTP，不能用 TestClient 的普通方法测试
- 生产环境必须限制 CORS origins 和上传文件大小

## 面试要点

| 问题 | 答案 |
|------|------|
| UploadFile 的内存策略？ | < 2MB 在内存（SpooledTemporaryFile），超过写磁盘 |
| WebSocket 和 HTTP 的区别？ | 全双工持久连接 vs 请求-响应短连接 |
| BackgroundTasks 适合什么？ | 轻量异步任务（发邮件等），重量级用 Celery |
| 生产环境怎么部署？ | gunicorn + uvicorn workers，多进程 |
