# 计划：添加深色/浅色主题切换功能

## 概述

在所有页面（教程页面 + Swagger UI + ReDoc）的导航栏右上角添加深色/浅色模式切换按钮（太阳/月亮图标）。Pico CSS v2 通过 `data-theme="dark"` 原生支持暗色模式，大部分 CSS 使用 Pico 变量可自动适配。主要工作：(1) 添加切换按钮，(2) 添加 JS 切换 + 持久化逻辑，(3) 为硬编码颜色添加暗色模式覆盖，(4) 自定义 Swagger UI 和 ReDoc 端点以支持主题切换。

## 现状分析

- `base.html` 第 2 行：`<html lang="zh-CN" data-theme="light">` — 硬编码为 light，无切换逻辑
- `tutorial.css`：约 80% 使用 Pico CSS 变量（自动适配），约 20% 为硬编码颜色需暗色覆盖
- `tutorial.js`：无主题相关代码
- `app.py`：使用 FastAPI 默认的 `/docs` 和 `/redoc` 端点，无自定义
- Pico CSS v2：原生支持 `data-theme="dark"`，切换属性即可适配框架样式
- Prism.js：使用 `prism-tomorrow`（暗色代码主题）— 两种模式下均可，无需改动

### 需要暗色覆盖的硬编码颜色

| 元素 | 行号 | 硬编码值 | 暗色模式下的问题 |
|------|------|----------|-----------------|
| Callout devtools | 204-216 | `#e3f2fd` 背景、`#1976d2` 边框/文字 | 浅色背景在暗色模式下不可见 |
| Callout source | 218-230 | `#e8f5e9` 背景、`#388e3c` 边框/文字 | 同上 |
| Callout interview | 232-244 | `#fff3e0` 背景、`#f57c00` 边框/文字 | 同上 |
| Callout warning | 246-258 | `#fce4ec` 背景、`#c62828` 边框/文字 | 同上 |
| 章节卡片悬停 | 319 | `rgba(0,0,0,0.08)` 阴影 | 暗色背景上太淡 |

## 修改方案

### 1. `base.html` — 在导航栏添加切换按钮

**文件**：`src/learn_fastapi/templates/base.html`

**内容**：在导航栏右侧 `<ul>` 中，现有链接之前插入主题切换按钮。

**方式**：
- 添加一个 `<li>`，内含 `<button>`，使用内联 SVG 太阳/月亮图标
- 按钮使用 `id="theme-toggle"` 供 JS 绑定
- 添加 `aria-label="切换主题"` 保证无障碍访问
- 用两个 `<span>` 分别包裹太阳和月亮图标，通过 CSS 类切换显示
- 在 `<head>` 中添加一段内联 `<script>` 用于 `initTheme()`，避免主题闪烁（FOUC）

```html
<!-- 导航栏右侧 ul 中添加 -->
<li>
  <button id="theme-toggle" aria-label="切换主题" class="outline secondary" style="padding:0.25rem 0.5rem;border:none;">
    <span class="theme-icon-light"><!-- 太阳 SVG --></span>
    <span class="theme-icon-dark"><!-- 月亮 SVG --></span>
  </button>
</li>
```

```html
<!-- <head> 中添加，在 CSS 链接之前 -->
<script>
  // 立即初始化主题，避免闪烁
  (function() {
    var t = localStorage.getItem("theme");
    if (!t) t = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", t);
  })();
</script>
```

### 2. `tutorial.js` — 添加主题切换逻辑

**文件**：`src/learn_fastapi/static/tutorial.js`

**内容**：在文件中添加 `toggleTheme()` 函数和事件绑定。

**方式**：
- 添加 `toggleTheme()`：在 "light" 和 "dark" 之间切换，更新 `data-theme`，保存到 `localStorage`
- 在 `DOMContentLoaded` 中绑定 `#theme-toggle` 按钮的点击事件
- `initTheme()` 已在 `base.html` 的内联脚本中执行，此处无需重复

### 3. `tutorial.css` — 添加暗色模式覆盖

**文件**：`src/learn_fastapi/static/tutorial.css`

**内容**：为硬编码颜色添加 `[data-theme="dark"]` 选择器覆盖，在文件末尾添加。

暗色 callout 配色方案（深色底 + 更亮的边框/文字）：

| Callout | 背景 | 边框/文字 |
|---------|------|----------|
| devtools | `#0d2137` | `#42a5f5` |
| source | `#0d2b15` | `#4caf50` |
| interview | `#2e1f00` | `#ffa726` |
| warning | `#2a0a10` | `#ef5350` |

同时添加主题切换图标的显示控制 CSS：
```css
.theme-icon-dark { display: none; }
[data-theme="dark"] .theme-icon-light { display: none; }
[data-theme="dark"] .theme-icon-dark { display: inline; }
```

### 4. `app.py` — 自定义 Swagger UI 和 ReDoc 端点

**文件**：`src/learn_fastapi/app.py`

**内容**：禁用 FastAPI 默认的 `/docs` 和 `/redoc`，创建自定义端点以支持主题切换。

**方式**：
- 在 `FastAPI()` 构造函数中设置 `docs_url=None`、`redoc_url=None`
- 创建自定义 `/docs` 路由，返回包含主题切换按钮的 Swagger UI HTML
- 创建自定义 `/redoc` 路由，返回包含主题切换按钮的 ReDoc HTML
- 使用 `fastapi.openapi.docs.get_swagger_ui_html()` 和 `get_redoc_html()` 获取基础 HTML，在其外层包裹主题切换 UI
- 或者直接手写完整的 HTML，嵌入主题切换的内联脚本和按钮样式

**自定义文档页面结构**：
- 页面顶部添加一个固定定位的工具栏，包含主题切换按钮
- 工具栏样式内联定义，不依赖 Pico CSS（文档页面不加载 Pico CSS）
- 复用相同的 `localStorage` key 和 `initTheme()` 逻辑，确保与教程页面共享主题偏好

### 5. 新增 `docs_theme.css` — 文档页面主题样式

**文件**：`src/learn_fastapi/static/docs_theme.css`（新建）

**内容**：为 Swagger UI 和 ReDoc 页面提供暗色模式覆盖样式。

**方式**：
- Swagger UI 暗色模式：覆盖 `.swagger-ui` 下的背景色、文字色等
- ReDoc 暗色模式：覆盖 ReDoc 的 CSS 变量
- 主题切换按钮样式
- 主题切换图标显示控制（同 tutorial.css 中的规则）

## 修改文件清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `src/learn_fastapi/templates/base.html` | 修改 | 添加切换按钮 + 内联 initTheme 脚本 |
| `src/learn_fastapi/static/tutorial.js` | 修改 | 添加 toggleTheme 函数和事件绑定 |
| `src/learn_fastapi/static/tutorial.css` | 修改 | 添加暗色模式覆盖 |
| `src/learn_fastapi/static/docs_theme.css` | 新建 | 文档页面暗色模式样式 |
| `src/learn_fastapi/app.py` | 修改 | 自定义 /docs 和 /redoc 端点 |

## 假设与决策

1. **无额外依赖** — 使用内联 SVG 图标，不引入图标库
2. **localStorage 持久化** — 主题选择跨会话和页面持久保存，教程页面和文档页面共享同一 key
3. **系统偏好作为回退** — 无已保存偏好时，尊重 `prefers-color-scheme`
4. **Prism.js 主题不变** — `prism-tomorrow`（暗色）在浅色和深色页面模式下均可
5. **响应体 / WebSocket 消息不变** — 它们已使用暗色背景（`#1e1e1e`），两种模式均可
6. **不重构为 CSS 自定义属性** — 保持现有 `[data-theme="dark"]` 覆盖模式，以最小化改动
7. **文档页面独立样式** — Swagger UI / ReDoc 不加载 Pico CSS，使用独立的 docs_theme.css

## 验证步骤

1. 运行 `pixi run dev`，打开教程首页
2. 确认切换按钮在导航栏右上角显示（太阳图标）
3. 点击切换：页面切换到暗色模式，图标变为月亮
4. 确认 callout 提示框、章节卡片在暗色模式下显示正确
5. 刷新页面：主题偏好持久保存
6. 导航到其他章节页面：主题偏好一致
7. 打开 `/docs`：确认主题切换按钮存在且功能正常
8. 打开 `/redoc`：确认主题切换按钮存在且功能正常
9. 在教程页面切换主题后访问 `/docs`：主题偏好一致
10. 测试移动端视口（768px 断点）：切换按钮仍可访问
