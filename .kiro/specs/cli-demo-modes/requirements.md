# 需求文档

## 功能概述

将现有的三个独立 CLI 命令（learn / simulate / live）改造为**一键启动 Web 服务 + 浏览器前端控制台**的交互方式，让用户无需记忆命令行参数，直接在浏览器中切换和操作三种教学模式。

## 用户故事

作为一名不熟悉 OAuth2 的开发者，我希望只需执行一条命令就能启动教学环境，并在浏览器中自由切换 learn / simulate / live 三种模式查看内容和操作流程，以便更轻松地从零理解 GitLab 与 OAuth2 的协作关系。

## 功能需求

### FR-001: 一键启动 Web 服务
- **类型**: 功能需求
- **优先级**: P0
- **描述**: When 用户执行单条启动命令（如 `python -m gitlab_oauth2_demo`）, the system shall 启动一个本地 HTTP 服务并在终端输出访问地址（默认 `http://localhost:5173`），同时尝试自动打开浏览器。
- **验收标准**:
  - [ ] AC1.1: WHEN 用户执行 `python -m gitlab_oauth2_demo` 不带任何子命令 THEN 系统启动本地 HTTP 服务并在终端打印可访问的 URL 地址
  - [ ] AC1.2: WHEN HTTP 服务启动成功 THEN 系统尝试调用 `webbrowser.open()` 自动打开浏览器访问该地址
  - [ ] AC1.3: WHEN 用户指定 `--port <端口号>` 参数 THEN 系统使用指定端口启动服务
  - [ ] AC1.4: WHEN 指定端口被占用 THEN 系统输出明确错误提示并退出

### FR-002: Web 前端控制台界面
- **类型**: 功能需求
- **优先级**: P0
- **描述**: When 用户在浏览器中访问服务地址, the system shall 展示一个前端控制台页面，包含模式选择导航（learn / simulate / live）和内容展示区域。
- **验收标准**:
  - [ ] AC2.1: WHEN 用户访问根路径 `/` THEN 页面展示三种模式的导航入口（learn、simulate、live），并以推荐学习顺序标注
  - [ ] AC2.2: WHEN 用户点击某个模式 THEN 页面切换到对应模式的内容展示区域，无需刷新页面
  - [ ] AC2.3: WHEN 用户处于任意模式中 THEN 页面提供返回/切换到其他模式的导航能力

### FR-003: Learn 模式 Web 化
- **类型**: 功能需求
- **优先级**: P0
- **描述**: When 用户在前端控制台选择 learn 模式, the system shall 将 OAuth2 概念讲解内容以结构化、可读性强的方式在页面中展示。
- **验收标准**:
  - [ ] AC3.1: WHEN 用户进入 learn 模式 THEN 页面展示 OAuth2 五大知识点（问题域、四角色、授权码流程6步、GitLab 配置项、令牌概念），内容与现有 `concepts.py` 输出一致
  - [ ] AC3.2: WHEN 内容展示时 THEN 页面对各知识点进行分节展示，支持目录导航或折叠展开，方便用户按需阅读

### FR-004: Simulate 模式 Web 化
- **类型**: 功能需求
- **优先级**: P0
- **描述**: When 用户在前端控制台选择 simulate 模式, the system shall 在页面中逐步展示模拟的 OAuth2 授权码流程，包括每步的 HTTP 请求/响应及解说。
- **验收标准**:
  - [ ] AC4.1: WHEN 用户进入 simulate 模式 THEN 页面展示模拟流程的起始状态，并提供「下一步」按钮进行分步操作
  - [ ] AC4.2: WHEN 用户点击「下一步」THEN 页面展示当前步骤的 HTTP 请求、响应内容及文字解说，与现有 `mock_flow.py` 的交互式输出内容一致
  - [ ] AC4.3: WHEN 用户选择「一口气跑完」模式 THEN 页面自动依次展示所有步骤，无需手动点击
  - [ ] AC4.4: WHEN 模拟流程全部完成 THEN 页面展示完成状态摘要，包含 state 校验、code 一次性、无效 token 被拒等安全细节演示结果

### FR-005: Live 模式 Web 化
- **类型**: 功能需求
- **优先级**: P1
- **描述**: When 用户在前端控制台选择 live 模式, the system shall 提供凭证配置界面并执行真实 GitLab OAuth2 授权流程，将结果展示在页面中。
- **验收标准**:
  - [ ] AC5.1: WHEN 用户进入 live 模式且环境变量未配置凭证 THEN 页面展示凭证配置表单（GitLab 地址、Client ID、Client Secret、Redirect URI、Scope），支持用户在前端填写
  - [ ] AC5.2: WHEN 用户已配置凭证（通过环境变量或前端表单）THEN 页面展示「开始授权」按钮，点击后引导用户跳转 GitLab 授权页面
  - [ ] AC5.3: WHEN GitLab 授权回调完成 THEN 页面展示获取到的 access_token（脱敏显示）及调用 `/api/v4/projects` 和 commits 接口的真实返回数据
  - [ ] AC5.4: IF 授权过程中发生错误（网络、凭证无效等）THEN 页面展示明确的错误信息和排查建议

### FR-006: 纯标准库实现约束
- **类型**: 约束需求
- **优先级**: P0
- **描述**: The system shall 保持纯 Python 标准库实现（`http.server`、`urllib`、`json`、`webbrowser` 等），前端使用内嵌的原生 HTML/CSS/JS，不引入任何需要 `pip install` 的第三方依赖。
- **验收标准**:
  - [ ] AC6.1: WHEN 项目运行时 THEN 无需执行 `pip install`，仅依赖 Python 3.7+ 标准库
  - [ ] AC6.2: WHEN 前端页面加载时 THEN 所有静态资源（HTML/CSS/JS）由 Python HTTP 服务内嵌提供，不依赖 CDN 或外部资源

## 技术约束

- 仅使用 Python 标准库（`http.server`、`urllib`、`json`、`webbrowser`、`threading` 等），不引入 Flask/FastAPI 等第三方框架
- 前端使用原生 HTML + CSS + JavaScript，不引入 React/Vue 等前端框架
- 后端通过 JSON API 向前端提供数据，前后端通过 HTTP 接口通信
- 保持与现有 `concepts.py`、`mock_flow.py`、`live_flow.py` 的核心逻辑复用，避免重复实现
- 默认服务端口 5173，支持通过命令行参数自定义

## API 依赖

- **GitLab OAuth2 授权端点**: `{GITLAB_BASE_URL}/oauth/authorize` — 用户授权页面
- **GitLab Token 端点**: `{GITLAB_BASE_URL}/oauth/token` — 用 code 换 access_token
- **GitLab API**: `{GITLAB_BASE_URL}/api/v4/projects`、`{GITLAB_BASE_URL}/api/v4/projects/<id>/repository/commits` — 获取项目和 commit 数据
- 以上仅 live 模式使用，learn 和 simulate 模式完全离线

## 非功能需求

### NFR-001: 启动速度
- **描述**: 服务启动到可访问的时间应满足即时体验预期
- AC1.1: WHEN 用户执行启动命令 THEN 服务在 2 秒内完成启动并可接受 HTTP 请求

### NFR-002: 浏览器兼容性
- **描述**: 前端控制台应在主流现代浏览器中正常运行
- AC2.1: 支持 Chrome 90+、Firefox 88+、Safari 14+、Edge 90+
