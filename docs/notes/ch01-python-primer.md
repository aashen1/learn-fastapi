# 第 1 章：Python 前置知识

学习 FastAPI 之前，需要理解 4 个 Python 概念。这些是 FastAPI 的基石。

## 1.1 类型注解（Type Hints）

Python 是动态类型语言，变量不需要声明类型。但从 Python 3.5 开始，你可以**标注**类型：

```python
# 没有类型注解 —— Python 传统写法
def greet(name):
    return f"Hello, {name}"

# 有类型注解 —— FastAPI 要求的写法
def greet(name: str) -> str:
    return f"Hello, {name}"
```

**类型注解不改变运行时行为**，Python 不会强制检查类型。但类型注解有三个关键作用：

### 作用 1：IDE 自动补全

```python
name: str = "Alice"
name.  # IDE 会列出 str 的所有方法：upper(), lower(), split()...
```

### 作用 2：静态类型检查（mypy）

```python
def add(a: int, b: int) -> int:
    return a + b

add("1", "2")  # mypy 会报错：Argument 1 to "add" has incompatible type "str"
```

### 作用 3：FastAPI 的魔法——自动校验和文档

这是最关键的！FastAPI 读取类型注解来：
- **自动校验**请求数据（`age: int` 传 `"abc"` 会返回 422 错误）
- **自动生成** API 文档（Swagger UI / ReDoc）
- **自动转换**数据类型（`"25"` → `25`）

### 常用类型

```python
from typing import Optional

# 基本类型
name: str = "Alice"
age: int = 25
price: float = 9.99
active: bool = True

# 容器类型（Python 3.9+ 写法）
tags: list[str] = ["python", "fastapi"]
scores: dict[str, int] = {"math": 90, "english": 85}

# Optional = 可以为 None
nickname: Optional[str] = None  # 等价于 str | None (Python 3.10+)
```

---

## 1.2 装饰器（Decorators）

### 函数是一等公民

在 Python 中，函数可以：
- 赋值给变量
- 作为参数传递
- 作为返回值

```python
def say_hello():
    return "Hello!"

greet = say_hello       # 函数赋值给变量
print(greet())          # 输出: Hello!
```

### 装饰器本质

装饰器是一个**接收函数、返回新函数**的函数：

```python
def timer(func):
    """记录函数执行时间的装饰器"""
    import time
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"{func.__name__} took {end - start:.3f}s")
        return result
    return wrapper

# 使用装饰器
@timer
def slow_function():
    time.sleep(1)
    return "done"

slow_function()  # 输出: slow_function took 1.001s
```

`@timer` 等价于 `slow_function = timer(slow_function)`。

### FastAPI 中的装饰器

```python
@app.get("/users")          # 装饰器：把函数注册到 GET /users 路由
def list_users():
    return [{"name": "Alice"}]
```

`@app.get("/users")` 做的事：把 `list_users` 函数注册到路由表中，当收到 `GET /users` 请求时调用它。

---

## 1.3 async/await 基础

### 餐厅比喻

**同步**：你去餐厅点餐，站在柜台等菜做好，端走后再点下一道。一次只能做一件事。

**异步**：你点完餐拿个号码牌坐下，服务员同时服务其他客人。菜好了叫你。等待期间你可以做别的事。

### 代码对比

```python
# 同步：等 2 秒才能继续
import time
def fetch_data():
    time.sleep(2)     # 阻塞 2 秒
    return "data"

# 异步：等待期间可以处理其他请求
import asyncio
async def fetch_data():
    await asyncio.sleep(2)  # 不阻塞，2 秒后恢复
    return "data"
```

### 关键规则

1. `async def` 定义异步函数
2. `await` 只能在 `async def` 函数内使用
3. `await` 表示"这里需要等待，先去做别的事"

### FastAPI 中的选择

```python
# 方式 1：async def（推荐，当有 await 操作时）
@app.get("/users")
async def list_users():
    data = await db.fetch_all()  # 异步数据库查询
    return data

# 方式 2：普通 def（当没有 await 操作时）
@app.get("/health")
def health_check():
    return {"status": "ok"}
```

FastAPI 足够聪明：`async def` 在事件循环中运行，普通 `def` 在线程池中运行。两种都能正常工作。

---

## 1.4 Pydantic 入门

Pydantic 是 FastAPI 的数据校验引擎。模板项目中已使用 `pydantic-settings`，现在看核心的 `BaseModel`：

### BaseModel：数据校验 + 序列化

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str | None = None  # 可选字段，默认 None

# 自动校验和转换
user = User(name="Alice", age="25")  # "25" 自动转为 25
print(user.name)   # "Alice"
print(user.age)    # 25 (int, 不是 str!)

# 校验失败
User(name="Alice", age="not_a_number")
# ValidationError: Input should be a valid integer
```

### Field：字段约束

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0, description="Must be positive")
    quantity: int = Field(ge=0, default=0)
```

### 为什么 FastAPI 依赖 Pydantic？

FastAPI 把请求的 JSON 数据传给 Pydantic 模型：
1. **自动解析** JSON → Python 对象
2. **自动校验** 类型、约束
3. **自动报错** 校验失败返回 422 + 详细错误信息
4. **自动文档** OpenAPI schema 从模型生成

---

## 面试要点

| 问题 | 答案 |
|------|------|
| 类型注解的三大作用？ | 校验、文档、IDE 补全 |
| `@app.get("/")` 做了什么？ | 把函数注册到路由表，绑定 GET / 路径 |
| async 不是"更快"，而是？ | "不阻塞"——等待期间可以处理其他请求 |
| Pydantic BaseModel 做了什么？ | 数据校验、类型转换、序列化 |
| FastAPI 中 sync 和 async 都能用吗？ | 是的，FastAPI 自动处理：async 走事件循环，sync 走线程池 |
