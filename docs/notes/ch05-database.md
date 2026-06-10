# 第 5 章：数据库集成

## 概念讲解

### 5.1 ORM 概念

**ORM**（Object-Relational Mapping）用 Python 对象操作数据库，不用写 SQL：

```python
# 不用 ORM：写原生 SQL
cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))

# 用 ORM：操作 Python 对象
item = await session.get(ItemModel, item_id)
```

好处：
- **数据库无关**：同一代码可切换 SQLite/PostgreSQL/MySQL
- **类型安全**：IDE 补全、mypy 检查
- **防 SQL 注入**：参数自动转义

### 5.2 SQLAlchemy 2.0 声明式模型

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Float, Integer

class Base(DeclarativeBase):
    pass

class ItemModel(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
```

`Mapped[int]` 是 SQLAlchemy 2.0 的类型注解方式，mypy 可以检查。

### 5.3 Pydantic Schema vs SQLAlchemy Model

这是面试高频问题！两者职责完全不同：

| | Pydantic Schema | SQLAlchemy Model |
|---|---|---|
| 位置 | `models/item.py` | `db/models.py` |
| 职责 | 数据校验、序列化 | 数据库表映射 |
| 数据来源 | HTTP 请求/响应 | 数据库 |
| 关键特性 | `Field(min_length=)` | `mapped_column(String(100))` |

转换流程：
```
HTTP 请求 JSON → Pydantic Schema (校验) → SQLAlchemy Model (存数据库)
数据库 → SQLAlchemy Model → Pydantic Schema (过滤/序列化) → HTTP 响应 JSON
```

### 5.4 异步数据库操作

```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# 创建异步引擎
engine = create_async_engine("sqlite+aiosqlite:///./app.db")

# 创建会话工厂
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)

# 在路由中使用
@router.get("/items/")
async def list_items(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ItemModel))
    return result.scalars().all()
```

关键点：
- `create_async_engine` + `aiosqlite` 驱动
- `async_sessionmaker` 创建异步会话
- 所有数据库操作都要 `await`
- `expire_on_commit=False` 防止 commit 后对象属性不可访问

### 5.5 数据库会话依赖

```python
async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

这是 FastAPI + SQLAlchemy 的标准模式：
- `yield` 前获取 session
- 路由使用 session
- `yield` 后自动 commit（成功）或 rollback（异常）

### 5.6 CRUD 分层

```
Router (路由层) → CRUD (数据操作层) → Model (ORM 模型层)
    ↓                  ↓                    ↓
  处理HTTP请求      执行数据库查询        定义表结构
  参数校验          不关心HTTP            不关心业务逻辑
  返回响应
```

## 实践要点

### 项目结构

```
src/learn_fastapi/
├── db/
│   ├── base.py       # DeclarativeBase
│   ├── engine.py     # engine + session + get_db 依赖
│   └── models.py     # SQLAlchemy ORM 模型
├── crud/
│   └── items.py      # 数据库 CRUD 操作
├── models/
│   └── item.py       # Pydantic schemas
└── routers/
    └── items.py      # 路由（调用 CRUD 层）
```

### 测试中的依赖覆盖

```python
# 用内存 SQLite 替代真实数据库
test_engine = create_async_engine("sqlite+aiosqlite://")
app.dependency_overrides[get_db] = override_get_db
```

### 表创建

开发环境用 `Base.metadata.create_all()`，生产环境用 **Alembic** 迁移。

## 面试要点

| 问题 | 答案 |
|------|------|
| Pydantic Schema 和 SQLAlchemy Model 的区别？ | Schema 负责校验/序列化，Model 负责数据库映射 |
| async session 的使用模式？ | yield session + 自动 commit/rollback |
| N+1 查询问题？ | 查询主表后循环查关联表，用 joinedload/subqueryload 解决 |
| 测试中如何隔离数据库？ | 用内存 SQLite + dependency_overrides |
| 开发和生产环境分别怎么建表？ | 开发用 create_all，生产用 Alembic 迁移 |
