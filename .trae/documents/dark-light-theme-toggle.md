# 计划：添加深色/浅色主题切换功能

## 概述

在所有页面的导航栏右上角添加深色/浅色模式切换按钮（太阳/月亮图标）。Pico CSS v2 已通过 `<html>` 上的 `data-theme="dark"` 原生支持暗色模式，且大部分 CSS 使用了 Pico 变量可自动适配。主要工作：(1) 添加切换按钮，(2) 添加 JS 切换 + 持久化逻辑，(3) 为硬编码颜色添加暗色模式覆盖。

## 现状分析

- `base.html` 第 2 行：`<html lang="zh-CN" data-theme="light">` — 硬编码为 light，无切换逻辑
- `tutorial.css`：约 80% 使用 Pico CSS 变量（自动适配），约 20% 为硬编码颜色需暗色覆盖
- `tutorial.js`：无主题相关代码
- Pico CSS v2：原生支持 `data-theme="dark"`，切换属性即可适配框架样式
- Prism.js：使用 `prism-tomorrow`（暗色代码主题）— 两种模式下均可，无需改动

### 需要暗色覆盖的硬编码颜色

| 元素 | 行号 | 硬编码值 | 暗色模式下的问题 |
|------|------|----------|-----------------|
| HTTP 方法标签 | 122-125 | `#61affe22`、`#49cc9022` 等 | 半透明在暗色背景上可接受，但文字颜色偏亮 |
| 响应状态标签 | 167-169 | 同上 | 同上 |
| 响应体 | 172-173 | `#1e1e1e` 背景、`#d4d4d4` 文字 | 已是暗色 — 两种模式均可 |
| Callout devtools | 204-216 | `#e3f2fd` 背景、`#1976d2` 边框/文字 | 浅色背景在暗色模式下不可见 |
| Callout source | 218-230 | `#e8f5e9` 背景、`#388e3c` 边框/文字 | 同上 |
| Callout interview | 232-244 | `#fff3e0` 背景、`#f57c00` 边框/文字 | 同上 |
| Callout warning | 246-258 | `#fce4ec` 背景、`#c62828` 边框/文字 | 同上 |
| WebSocket 消息 | 444-445 | `#1e1e1e` 背景、`#d4d4d4` 文字 | 已是暗色 — 两种模式均可 |
| 章节卡片悬停 | 319 | `rgba(0,0,0,0.08)` 阴影 | 暗色背景上太淡 |

## 修改方案

### 1. `base.html` — 在导航栏添加切换按钮

**内容**：在导航栏右侧 `<ul>` 中，现有链接之前插入主题切换按钮。

**原因**：导航栏右侧已有 Swagger/ReDoc 链接的 `<ul>`，切换按钮自然放在最前面。

**方式**：
- 添加一个 `<li>`，内含 `<button>`，使用内联 SVG 太阳/月亮图标
- 按钮使用 `id="theme-toggle"` 供 JS 绑定
- 添加 `aria-label` 保证无障碍访问
- 用两个 `<span>` 分别包裹太阳和月亮图标，通过 CSS 类切换显示

```html
<li>
  <button id="theme-toggle" aria-label="切换主题" class="outline secondary" style="padding:0.25rem 0.5rem;border:none;">
    <span class="theme-icon-light"><!-- 太阳 SVG --></span>
    <span class="theme-icon-dark"><!-- 月亮 SVG --></span>
  </button>
</li>
```

### 2. `tutorial.js` — 添加主题切换逻辑

**内容**：在文件顶部添加主题初始化和切换函数。

**原因**：需要 (a) 从 `localStorage` 读取已保存的偏好，(b) 以 `prefers-color-scheme` 系统偏好为回退，(c) 点击按钮时切换，(d) 持久化选择。

**方式**：
- 添加 `initTheme()`：读取 `localStorage.getItem("theme")`，回退到 `prefers-color-scheme` 媒体查询，设置 `<html>` 的 `data-theme`
- 添加 `toggleTheme()`：在 "light" 和 "dark" 之间切换，更新 `data-theme`，保存到 `localStorage`
- 在 `DOMContentLoaded` 中绑定点击事件
- **立即调用** `initTheme()`（在 DOMContentLoaded 之前），避免主题闪烁（FOUC）

### 3. `tutorial.css` — 添加暗色模式覆盖

**内容**：为硬编码颜色添加 `[data-theme="dark"]` 选择器覆盖。

**原因**：Pico CSS 变量自动适配，但 callout 提示框、方法标签等硬编码颜色需要显式暗色变体。

**方式**：在 `tutorial.css` 末尾添加覆盖区段：

```css
/* ── Dark Mode Overrides ─────────────────────────────── */

[data-theme="dark"] .callout-devtools {
  background: #0d2137;
  border-color: #42a5f5;
}
[data-theme="dark"] .callout-devtools::before {
  color: #42a5f5;
}
/* ... source、interview、warning 同理 ... */

[data-theme="dark"] .chapter-card:hover {
  box-shadow: 0 2px 8px rgba(255,255,255,0.06);
}

/* 主题切换图标显示控制 */
.theme-icon-dark { display: none; }
[data-theme="dark"] .theme-icon-light { display: none; }
[data-theme="dark"] .theme-icon-dark { display: inline; }
```

暗色 callout 配色方案（深色底 + 更亮的边框/文字）：

| Callout | 背景 | 边框/文字 |
|---------|------|----------|
| devtools | `#0d2137` | `#42a5f5` |
| source | `#0d2b15` | `#4caf50` |
| interview | `#2e1f00` | `#ffa726` |
| warning | `#2a0a10` | `#ef5350` |

## 假设与决策

1. **无额外依赖** — 使用内联 SVG 图标，不引入图标库
2. **localStorage 持久化** — 主题选择跨会话和页面持久保存
3. **系统偏好作为回退** — 无已保存偏好时，尊重 `prefers-color-scheme`
4. **Prism.js 主题不变** — `prism-tomorrow`（暗色）在浅色和深色页面模式下均可
5. **响应体 / WebSocket 消息不变** — 它们已使用暗色背景（`#1e1e1e`），两种模式均可
6. **不重构为 CSS 自定义属性** — 保持现有 `[data-theme="dark"]` 覆盖模式，而非将所有颜色重构为 CSS 变量，以最小化改动

## 验证步骤

1. 运行 `pixi run dev`，打开网站
2. 确认切换按钮在所有页面导航栏右上角显示
3. 点击切换：页面在浅色和深色模式间切换
4. 确认 callout 提示框、方法标签、章节卡片在两种模式下显示正确
5. 刷新页面：主题偏好持久保存（检查 localStorage）
6. 在新标签页打开：主题偏好被尊重
7. 测试系统暗色模式：默认主题跟随系统偏好
8. 测试移动端视口（768px 断点）：切换按钮仍可访问
