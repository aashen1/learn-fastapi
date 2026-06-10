# FastAPI 求职学习笔记

面向求职的 FastAPI 系统学习路线，从零到面试冲刺。

## 学习路线

| 章节 | 主题 | 笔记 | 核心代码 |
|------|------|------|----------|
| 第 0 章 | 项目准备 | [ch00-preparation.md](ch00-preparation.md) | `app.py`, `pixi.toml` |
| 第 1 章 | Python 前置知识 | [ch01-python-primer.md](ch01-python-primer.md) | — |
| 第 2 章 | FastAPI 第一个应用 | [ch02-first-app.md](ch02-first-app.md) | `app.py`, `routers/items.py`, `models/item.py` |
| 第 3 章 | Pydantic 深入 | [ch03-pydantic-deep-dive.md](ch03-pydantic-deep-dive.md) | `models/item.py` |
| 第 4 章 | 依赖注入 | [ch04-dependency-injection.md](ch04-dependency-injection.md) | `dependencies.py`, `routers/items.py` |
| 第 5 章 | 数据库集成 | [ch05-database.md](ch05-database.md) | `db/`, `crud/` |
| 第 6 章 | 认证与授权 | [ch06-auth.md](ch06-auth.md) | `auth/`, `routers/auth.py` |
| 第 7 章 | 中间件与错误处理 | [ch07-middleware-errors.md](ch07-middleware-errors.md) | `middleware/`, `exceptions.py` |
| 第 8 章 | 测试 | [ch08-testing.md](ch08-testing.md) | `tests/` |
| 第 9 章 | 进阶主题 | [ch09-advanced.md](ch09-advanced.md) | `routers/upload.py`, `routers/ws.py` |
| 第 10 章 | 面试冲刺 | [ch10-interview.md](ch10-interview.md) | — |

## 每章结构

每篇笔记包含三部分：

1. **概念讲解** —— 原理和背景，配合代码示例
2. **实践要点** —— 对应项目中的代码位置和关键实现
3. **面试要点** —— 高频面试题速查表

## 快速命令

```bash
pixi run dev          # 启动开发服务器
pixi run test         # 运行测试
pixi run lint         # 代码检查
pixi run typecheck    # 类型检查
```
