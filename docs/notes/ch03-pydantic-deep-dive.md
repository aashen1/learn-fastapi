# 第 3 章：Pydantic 深入

## 概念讲解

### 3.1 模型设计模式：为什么要多个模型？

一个常见的初学者错误是用同一个模型处理创建、更新和响应：

```python
# 错误做法：一个模型打天下
class Item(BaseModel):
    id: int          # 创建时不需要（自动生成）
    name: str
    description: str | None  # 更新时可能不传
    price: float
```

问题：
- 创建时 `id` 不应该由客户端提供
- 更新时所有字段都应该是可选的（部分更新）
- 响应时可能需要过滤敏感字段

正确做法是**三个模型各司其职**：

```python
class ItemCreate(BaseModel):
    """创建时用：name 和 price 必填"""
    name: str
    price: float
    description: str | None = None

class ItemUpdate(BaseModel):
    """更新时用：所有字段可选"""
    name: str | None = None
    price: float | None = None
    description: str | None = None

class ItemResponse(BaseModel):
    """响应时用：包含 id，控制暴露字段"""
    id: int
    name: str
    price: float
    description: str | None
```

这就是**最小暴露原则**：每个接口只暴露它需要的数据。

### 3.2 字段校验

#### Field 约束

```python
from pydantic import Field

class Product(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0)           # 大于 0
    quantity: int = Field(ge=0)          # 大于等于 0
    discount: float = Field(le=1.0)      # 小于等于 1.0
    code: str = Field(pattern=r"^[A-Z]{3}-\d{4}$")  # 正则匹配
```

常用约束：
- 字符串：`min_length`, `max_length`, `pattern`
- 数值：`gt`(>), `ge`(>=), `lt`(<), `le`(<=)
- 通用：`default`, `description`, `examples`

#### 自定义校验器 field_validator

当内置约束不够用时，写自定义校验：

```python
from pydantic import field_validator

class ItemCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_must_start_with_letter(cls, v: str) -> str:
        if not v[0].isalpha():
            raise ValueError("Name must start with a letter")
        return v
```

`field_validator` 的 mode 参数：
- `mode="after"`（默认）：Pydantic 先做类型转换，再调用校验器
- `mode="before"`：先调用校验器，再做类型转换（适合预处理原始输入）

#### 模型级校验 model_validator

当校验涉及多个字段的关联关系：

```python
from pydantic import model_validator

class ItemCreate(BaseModel):
    name: str
    description: str | None = None

    @model_validator(mode="after")
    def description_longer_than_name(self) -> ItemCreate:
        if self.description and len(self.description) <= len(self.name):
            raise ValueError("Description must be longer than name")
        return self
```

### 3.3 序列化控制

#### model_dump()

```python
item = ItemCreate(name="Widget", price=9.99, tags=["home"])

item.model_dump()          # {"name": "Widget", "price": 9.99, "tags": ["home"]}
item.model_dump(exclude={"tags"})  # {"name": "Widget", "price": 9.99}
item.model_dump(include={"name", "price"})  # 同上
item.model_dump_json()     # JSON 字符串
```

#### exclude_unset —— 部分更新的关键

```python
# 客户端只传了 price
update = ItemUpdate(price=14.99)

update.model_dump()           # {"name": None, "price": 14.99, "description": None}
update.model_dump(exclude_unset=True)  # {"price": 14.99}  ← 只包含实际传的字段
```

这就是 PUT 路由中 `model_dump(exclude_unset=True)` 的意义：只更新客户端实际提供的字段。

#### ConfigDict

```python
from pydantic import ConfigDict

class ItemCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,  # 自动去除字符串首尾空格
        str_min_length=1,           # 空字符串校验失败
        from_attributes=True,       # 允许从 ORM 对象创建（后面数据库章节会用到）
    )
```

### 3.4 pydantic-settings 回顾

模板项目中的 `Settings` 类继承自 `BaseSettings`（不是 `BaseModel`）：

| | BaseModel | BaseSettings |
|---|---|---|
| 数据来源 | 代码中显式传入 | 环境变量 + .env 文件 |
| 用途 | API 请求/响应 | 应用配置 |
| 缓存 | 无 | 通常配合 `@lru_cache` 单例 |

## 实践要点

### 关键代码位置

- Item 模型（含校验器）：`models/item.py`
- `model_dump(exclude_unset=True)` 使用：`routers/items.py` 的 `update_item`
- pydantic-settings 配置：`config.py`

### 校验器执行顺序

1. `mode="before"` 的 field_validator
2. 类型转换
3. `mode="after"` 的 field_validator
4. model_validator

## 面试要点

| 问题 | 答案 |
|------|------|
| 为什么需要 Create/Update/Response 多个模型？ | 最小暴露原则，每个接口只暴露需要的数据 |
| field_validator 的 mode="before" vs "after"？ | before 在类型转换前执行，after 在转换后执行 |
| model_dump(exclude_unset=True) 的作用？ | 只包含客户端实际传入的字段，用于部分更新 |
| Pydantic v2 比 v1 快多少？ | 5-50 倍（核心用 Rust 重写） |
| BaseSettings 和 BaseModel 的区别？ | BaseSettings 从环境变量读取，BaseModel 从代码传入 |
