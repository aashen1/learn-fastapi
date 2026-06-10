# 第 6 章：认证与授权

## 概念讲解

### 6.1 认证 vs 授权

- **认证（Authentication）**：你是谁？——验证身份（登录）
- **授权（Authorization）**：你能做什么？——检查权限（角色/权限）

### 6.2 JWT 原理

JWT（JSON Web Token）由三部分组成：`Header.Payload.Signature`

```
eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJhbGljZSIsImV4cCI6MTcwMDAwMDAwMH0.signature
│  Header      │  Payload                    │  Signature      │
│  算法+类型    │  用户数据（sub, exp等）       │  签名（防篡改）  │
```

- **Header**：算法和类型（`{"alg": "HS256", "typ": "JWT"}`）
- **Payload**：声明（claims），如 `sub`（主体/用户名）、`exp`（过期时间）
- **Signature**：用密钥签名，防止篡改

**无状态认证**：服务端不存储 session，每次请求带上 token 即可验证。适合微服务架构。

**Access Token vs Refresh Token**：
- Access Token：短期（如 30 分钟），用于 API 访问
- Refresh Token：长期（如 7 天），用于刷新 Access Token

### 6.3 OAuth2 Password Flow

FastAPI 内置了 OAuth2 Password Flow：

```
1. 客户端 POST /auth/token  {username, password}
2. 服务端验证 → 返回 {access_token, token_type}
3. 客户端后续请求 Header: Authorization: Bearer <token>
4. 服务端验证 token → 返回数据
```

```python
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

@router.get("/me")
async def read_me(token: str = Depends(oauth2_scheme)):
    # token 自动从 Authorization header 提取
    ...
```

### 6.4 密码安全

**永远不存明文密码**。使用 bcrypt 加盐哈希：

```python
import bcrypt

# 哈希
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

# 验证
bcrypt.checkpw(password.encode(), hashed)
```

为什么用 bcrypt？
- **加盐**：相同密码产生不同哈希
- **慢**：故意设计为慢算法，防止暴力破解
- **自适应**：可通过 rounds 参数调整计算量

### 6.5 完整认证流程

```
注册: POST /auth/register {username, password}
  → hash_password(password) → 存入数据库

登录: POST /auth/token {username, password}
  → authenticate_user() → 验证密码
  → create_access_token({sub: username}) → 返回 JWT

访问受保护路由: GET /auth/me Authorization: Bearer <token>
  → decode_access_token(token) → 提取 username
  → get_user_by_username() → 返回用户信息
```

## 实践要点

### 代码结构

```
src/learn_fastapi/
├── auth/
│   ├── password.py       # bcrypt 哈希和验证
│   ├── jwt.py            # JWT 创建和解码
│   └── dependencies.py   # get_current_user 依赖
├── models/user.py        # UserCreate/UserResponse/Token
├── db/user_model.py      # UserModel ORM
├── crud/users.py         # 用户 CRUD
└── routers/auth.py       # 注册/登录/当前用户路由
```

### 关键安全配置

- `SECRET_KEY`：JWT 签名密钥，**必须**在生产环境更换
- 密码长度限制：至少 8 字符，包含字母和数字
- Token 过期时间：30 分钟

## 面试要点

| 问题 | 答案 |
|------|------|
| JWT 的优缺点？ | 优点：无状态、适合微服务；缺点：无法主动撤销、token 较大 |
| OAuth2 Password Flow 适用场景？ | 第一方应用（自己的前端）；第三方用 Authorization Code Flow |
| 密码存储方式？ | bcrypt 加盐哈希，不能用 MD5/SHA（太快，易暴力破解） |
| 如何保护路由？ | 用 `Depends(get_current_user)` 注入认证依赖 |
| Access Token 和 Refresh Token 的区别？ | Access Token 短期用于 API 访问，Refresh Token 长期用于刷新 |
