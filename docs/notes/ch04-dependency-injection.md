# 第 4 章：依赖注入

## 概念讲解

### 4.1 什么是依赖注入（DI）？

**问题**：路由函数需要数据库连接、分页参数、当前用户等"依赖"。如果每个函数都自己创建这些依赖，代码会重复且难以测试。

**解决方案**：依赖注入——把依赖的**创建**和**使用**分离。

```python
# 没有 DI：每个路由自己处理分页
@router.get("/items/")
def list_items(skip: int = 0, limit: int = 100):
    ...

@router.get("/users/")
def list_users(skip: int = 0, limit: int = 100):
    ...

# 有 DI：分页逻辑复用
@router.get("/items/")
def list_items(pagination: PaginationParams = Depends()):
    skip = pagination.skip

@router.get("/users/")
def list_users(pagination: PaginationParams = Depends()):
    skip = pagination.skip
```

### 4.2 FastAPI 的 Depends() 机制

FastAPI 的 `Depends()` 是依赖注入的核心：

```python
from fastapi import Depends

# 函数作为依赖
def get_pagination(skip: int = 0, limit: int = 100) -> PaginationParams:
    return PaginationParams(skip=skip, limit=limit)

@router.get("/items/")
def list_items(pagination: PaginationParams = Depends(get_pagination)):
    ...
```

**执行流程**：
1. FastAPI 看到 `Depends(get_pagination)`
2. 调用 `get_pagination()`，自动解析其参数（skip, limit 从查询参数来）
3. 把返回值注入到 `list_items` 的 `pagination` 参数

### 4.3 类作为依赖

用 dataclass 或普通类作为依赖，`__init__` 的参数自动解析：

```python
from dataclasses import dataclass

@dataclass
class PaginationParams:
    skip: int = Query(default=0, ge=0)
    limit: int = Query(default=100, ge=1, le=1000)

@router.get("/items/")
def list_items(pagination: PaginationParams = Depends()):
    ...
```

`Depends()` 不传参数时，FastAPI 自动用 `PaginationParams` 的 `__init__` 解析参数。

### 4.4 依赖的缓存

**同一请求中**，相同依赖只执行一次：

```python
def get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()

# 同一个请求中，两个路由参数共享同一个 db 实例
@router.get("/items/")
def list_items(db: Session = Depends(get_db)):
    ...
```

**跨请求**不缓存——每个请求都重新执行依赖。

### 4.5 全局依赖

在 app 或 router 级别添加依赖，所有路由都会执行：

```python
# 所有 items 路由都需要验证 API Key
router = APIRouter(
    prefix="/items",
    dependencies=[Depends(verify_api_key)],
)
```

### 4.6 依赖嵌套

依赖可以依赖其他依赖：

```python
def get_db(): ...
def get_current_user(db: Session = Depends(get_db)): ...

@router.get("/me")
def read_me(user: User = Depends(get_current_user)):
    # FastAPI 自动先执行 get_db，再执行 get_current_user
    ...
```

## 实践要点

### 关键代码位置

- 分页依赖：`dependencies.py` 的 `PaginationParams`
- 使用依赖：`routers/items.py` 的 `list_items`

### ruff B008 规则

ruff 不允许在函数参数默认值中调用 `Depends()`，需要赋值给模块级变量：

```python
# 不允许
def list_items(p: PaginationParams = Depends()): ...

# 正确
_dep_pagination = Depends(PaginationParams)
def list_items(p: PaginationParams = _dep_pagination): ...
```

## 面试要点

| 问题 | 答案 |
|------|------|
| Depends 的缓存机制？ | 同一请求中相同依赖只执行一次，跨请求不缓存 |
| DI 的三大好处？ | 可测试（Mock 依赖）、可复用（分页等）、关注点分离 |
| FastAPI DI vs Spring DI？ | FastAPI 是函数级（轻量），Spring 是类级（IoC 容器） |
| 全局依赖怎么加？ | `APIRouter(dependencies=[Depends(...)])` 或 `FastAPI(dependencies=[...])` |
| 依赖可以嵌套吗？ | 可以，依赖可以依赖其他依赖，FastAPI 自动解析依赖图 |
