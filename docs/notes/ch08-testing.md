# 第 8 章：测试

## 概念讲解

### 8.1 TestClient

FastAPI 的 `TestClient` 基于 httpx，直接调用 ASGI app，**不走网络**：

```python
from fastapi.testclient import TestClient
from learn_fastapi.app import app

client = TestClient(app)
response = client.get("/health")
assert response.status_code == 200
```

### 8.2 测试策略

**测试金字塔**：
```
     /  E2E  \        少量：完整流程测试
    / 集成测试 \       适量：API + 数据库
   /  单元测试  \      大量：纯逻辑函数
```

- **单元测试**：测试单个函数（如 `hash_password`）
- **集成测试**：测试 API 端点 + 数据库
- **E2E 测试**：测试完整用户流程

### 8.3 依赖覆盖（核心技巧）

`app.dependency_overrides` 是 FastAPI 测试的核心：

```python
# 生产用真实数据库
async def get_db():
    async with SessionFactory() as session:
        yield session

# 测试用内存数据库
async def override_get_db():
    async with TestSessionFactory() as session:
        yield session

# 替换！
app.dependency_overrides[get_db] = override_get_db
```

这样所有使用 `Depends(get_db)` 的路由都会自动使用测试数据库。

### 8.4 测试隔离

每个测试应该独立运行，不依赖其他测试的状态：

```python
@pytest.fixture(autouse=True)
def _setup_db():
    # 每个测试前创建表
    create_tables()
    yield
    # 每个测试后删除表
    drop_tables()
```

### 8.5 测试认证端点

```python
def test_get_me():
    # 1. 注册
    client.post("/auth/register", json={"username": "test", "password": "test1234"})
    # 2. 登录获取 token
    token = client.post("/auth/token", json={...}).json()["access_token"]
    # 3. 用 token 访问受保护路由
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
```

## 实践要点

### 项目中的测试文件

- `tests/conftest.py`：共享 fixture（数据库设置、环境变量隔离）
- `tests/test_items.py`：Item CRUD 测试
- `tests/test_auth.py`：认证流程测试
- `tests/test_app.py`：应用实例测试
- `tests/test_config.py`：配置测试
- `tests/test_logging.py`：日志测试

### 运行测试

```bash
pixi run test                    # 运行所有测试
pixi run test tests/test_auth.py # 只运行 auth 测试
pixi run test -v                 # 详细输出
```

## 面试要点

| 问题 | 答案 |
|------|------|
| TestClient 本质是什么？ | httpx 直接调用 ASGI app，不走网络 |
| dependency_overrides 的作用？ | 测试时替换依赖（如用内存数据库替代真实数据库） |
| 测试金字塔？ | 多单元测试、少集成测试、极少 E2E 测试 |
| 如何测试受保护路由？ | 先注册/登录获取 token，再在请求头中带上 Bearer token |
