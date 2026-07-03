# 开发任务

## 概览
- **Feature**: cli-demo-modes（CLI 教学程序改造为 Web 前端控制台）
- **任务数**: 5
- **项目大类**: Python Web 应用（标准库）
- **架构**: 单进程 http.server + 内嵌 SPA 前端

## 需求覆盖矩阵

| 验收标准 | 描述 | 对应任务 | 覆盖状态 |
|----------|------|----------|----------|
| AC1.1 | 无参命令启动 HTTP 服务并打印 URL | Task 0 | ✅ |
| AC1.2 | 启动后自动打开浏览器 | Task 0 | ✅ |
| AC1.3 | 支持 `--port` 参数 | Task 0 | ✅ |
| AC1.4 | 端口占用时明确报错 | Task 0 | ✅ |
| AC2.1 | 根路径展示三模式导航入口 | Task 1 | ✅ |
| AC2.2 | 点击切换模式无需刷新 | Task 1 | ✅ |
| AC2.3 | 任意模式可返回/切换 | Task 1 | ✅ |
| AC3.1 | Learn 展示五大知识点 | Task 2 | ✅ |
| AC3.2 | 分节展示，支持折叠 | Task 2 | ✅ |
| AC4.1 | Simulate 起始状态 + 下一步按钮 | Task 3 | ✅ |
| AC4.2 | 展示 HTTP 请求/响应及解说 | Task 3 | ✅ |
| AC4.3 | 一口气跑完模式 | Task 3 | ✅ |
| AC4.4 | 完成状态摘要 | Task 3 | ✅ |
| AC5.1 | 未配凭证时展示配置表单 | Task 4 | ✅ |
| AC5.2 | 已配凭证展示开始授权按钮 | Task 4 | ✅ |
| AC5.3 | 授权完成展示脱敏 token + 数据 | Task 4 | ✅ |
| AC5.4 | 错误时展示排查建议 | Task 4 | ✅ |
| AC6.1 | 无需 pip install | Task 0 | ✅ |
| AC6.2 | 静态资源内嵌提供 | Task 1 | ✅ |

## 任务列表

### Task 0: 项目基础准备 — Web 服务启动框架 ✅
**关联需求**: FR-001 (AC1.1, AC1.2, AC1.3, AC1.4), FR-006 (AC6.1)
**目标**: 搭建 Web 服务启动框架，实现一键启动 HTTP 服务、端口管理、自动打开浏览器，并改造入口文件保持 CLI 兼容。
**依赖**: 无

**实施**:
1. 创建 `gitlab_oauth2_demo/web_server.py`：
   - 实现 `WebHandler(BaseHTTPRequestHandler)` 基础路由分发骨架（暂只处理 `GET /` 返回占位 HTML）
   - 实现 `start(port=5173)` 函数：创建 `HTTPServer`，打印访问 URL，调用 `webbrowser.open()`
   - 端口占用捕获 `OSError`，打印明确提示后 `sys.exit(1)`
2. 创建 `gitlab_oauth2_demo/api_handlers.py`：模块骨架，定义空函数占位
3. 创建 `gitlab_oauth2_demo/static.py`：定义 `INDEX_HTML` 占位字符串（最小 HTML）
4. 改造 `gitlab_oauth2_demo/__main__.py`：
   - 无参数 / 无子命令时调用 `web_server.start(port)`
   - 添加 `--port` 参数解析
   - 保留 `learn` / `simulate` / `live` 子命令原有逻辑

**文件**:
- `gitlab_oauth2_demo/web_server.py`（新增）
- `gitlab_oauth2_demo/api_handlers.py`（新增）
- `gitlab_oauth2_demo/static.py`（新增）
- `gitlab_oauth2_demo/__main__.py`（改造）

**验证**:
- `python -m gitlab_oauth2_demo` 启动后终端打印 `http://localhost:5173`
- `python -m gitlab_oauth2_demo --port 9999` 使用 9999 端口
- 浏览器可访问并看到占位页面
- `python -m gitlab_oauth2_demo learn` 仍正常输出原有内容
- 确认无任何 `pip install` 依赖

---

### Task 1: Web 前端控制台 — SPA 框架与路由 ✅
**关联需求**: FR-002 (AC2.1, AC2.2, AC2.3), FR-006 (AC6.2)
**目标**: 实现完整的 SPA 前端框架，包含导航栏、三模式卡片首页、Hash 路由切换，所有静态资源内嵌在 Python 模块中。
**依赖**: Task 0

**实施**:
1. 完善 `gitlab_oauth2_demo/static.py`：
   - `INDEX_HTML`：包含导航栏（Learn/Simulate/Live tab）、内容容器 `<div id="app">`、引入 CSS/JS
   - `STYLE_CSS`：响应式布局、导航栏样式、卡片样式、模式切换动画
   - `APP_JS`：Hash 路由实现（`hashchange` 监听），首页三卡片渲染，模式切换逻辑（DOM 动态替换），API 请求封装 `fetchAPI()`
2. 完善 `web_server.py` 路由：
   - `GET /` → 返回 `INDEX_HTML`（Content-Type: text/html）
   - `GET /static/style.css` → 返回 `STYLE_CSS`（Content-Type: text/css）
   - `GET /static/app.js` → 返回 `APP_JS`（Content-Type: application/javascript）
   - 404 处理：未匹配路由返回 JSON 错误

**文件**:
- `gitlab_oauth2_demo/static.py`（完善）
- `gitlab_oauth2_demo/web_server.py`（完善路由）

**验证**:
- 浏览器访问 `http://localhost:5173` 显示首页三卡片（learn/simulate/live），标注推荐顺序
- 点击任意模式卡片，URL Hash 变化，内容区切换（暂显示占位内容）
- 导航栏 tab 可随时切换回其他模式，无需刷新页面
- 所有资源从服务内嵌返回，DevTools Network 面板无外部请求

---

### Task 2: Learn 模式 Web 化 ✅
**关联需求**: FR-003 (AC3.1, AC3.2)
**目标**: 将 `concepts.py` 的概念讲解内容以结构化 JSON API 提供，前端实现分节折叠展示。
**依赖**: Task 1

**实施**:
1. 改造 `gitlab_oauth2_demo/concepts.py`：
   - 新增 `get_sections() -> list[dict]` 函数，返回 5 个知识点的结构化数据：`[{"title": "...", "content": "..."}, ...]`
   - 内容与现有 `print_concepts()` 输出保持一致，content 为多行文本
   - 保持 `print_concepts()` 函数不变（CLI 兼容）
2. 实现 `api_handlers.py` 中的 `handle_learn(handler)` 函数：
   - 调用 `concepts.get_sections()` 获取数据
   - 返回 JSON：`{"sections": [...]}`
3. 在 `web_server.py` 注册路由 `GET /api/learn` → `handle_learn`
4. 完善 `static.py` 的 `APP_JS`：
   - Learn 视图：`fetch('/api/learn')` 获取数据后渲染
   - 使用 `<details><summary>` 实现折叠面板
   - 侧边目录导航（可选，知识点标题列表）

**文件**:
- `gitlab_oauth2_demo/concepts.py`（新增 `get_sections()`）
- `gitlab_oauth2_demo/api_handlers.py`（实现 `handle_learn`）
- `gitlab_oauth2_demo/web_server.py`（注册路由）
- `gitlab_oauth2_demo/static.py`（Learn 视图 JS）

**验证**:
- `curl http://localhost:5173/api/learn` 返回包含 5 个 section 的 JSON
- 浏览器 Learn 模式页面展示 5 个折叠面板，标题清晰
- 点击标题可展开/折叠对应内容
- 内容与 `python -m gitlab_oauth2_demo learn` CLI 输出一致

---

### Task 3: Simulate 模式 Web 化 ✅
**关联需求**: FR-004 (AC4.1, AC4.2, AC4.3, AC4.4)
**目标**: 实现模拟流程的服务端会话管理和分步/全量 API，前端实现分步播放和自动播放两种交互模式。
**依赖**: Task 1

**实施**:
1. 改造 `gitlab_oauth2_demo/mock_flow.py`：
   - 新增 `SimulationSession` 类：
     - `__init__()`：初始化 FakeGitLab + FakeClient 状态，设置步骤列表
     - `total_steps` 属性：返回总步骤数
     - `next_step() -> dict`：执行并返回下一步数据 `{"step": n, "actor": "...", "title": "...", "request": "...", "response": "...", "explanation": "...", "done": bool}`
     - `run_all() -> dict`：执行全部步骤，返回 `{"steps": [...], "summary": "..."}`
   - summary 包含 state 校验结果、code 一次性验证、无效 token 拒绝演示
   - 保持现有 `run_simulation()` 不变（CLI 兼容）
2. 实现 `api_handlers.py` 中的 Simulate 处理函数：
   - `handle_simulate_start(handler)`：创建 `SimulationSession` 存入内存字典，返回 `session_id` + `total_steps`
   - `handle_simulate_step(handler)`：根据 `session_id` 查找会话，调用 `next_step()`
   - `handle_simulate_all(handler)`：创建会话并 `run_all()`
   - 会话管理：`secrets.token_hex(8)` 生成 ID，5 分钟过期自动清理
3. 在 `web_server.py` 注册路由：
   - `POST /api/simulate/start`
   - `POST /api/simulate/step`
   - `POST /api/simulate/all`
4. 完善 `static.py` 的 `APP_JS`：
   - Simulate 视图：初始显示两按钮「开始分步」和「一口气跑完」
   - 分步模式：每次点击"下一步"，请求 `/api/simulate/step` 并渲染步骤卡片（actor + title + request/response 代码块 + explanation）
   - 自动模式：请求 `/api/simulate/all`，用 setInterval 逐步展示
   - 完成状态：展示 summary 摘要卡片，提供"重新开始"按钮

**文件**:
- `gitlab_oauth2_demo/mock_flow.py`（新增 `SimulationSession` 类）
- `gitlab_oauth2_demo/api_handlers.py`（实现 simulate 处理函数）
- `gitlab_oauth2_demo/web_server.py`（注册路由）
- `gitlab_oauth2_demo/static.py`（Simulate 视图 JS）

**验证**:
- `curl -X POST http://localhost:5173/api/simulate/start` 返回 session_id 和 total_steps
- 连续 POST `/api/simulate/step` 能逐步获取每步数据直到 `done: true`
- `POST /api/simulate/all` 一次返回全部步骤 + summary
- 浏览器分步模式：点击"下一步"逐步展示 HTTP 请求/响应和解说
- 浏览器自动模式：点击"一口气跑完"自动播放全部步骤
- 最后展示 summary 含 state 校验、code 一次性、无效 token 被拒结论

---

### Task 4: Live 模式 Web 化 ✅
**关联需求**: FR-005 (AC5.1, AC5.2, AC5.3, AC5.4)
**目标**: 实现凭证配置表单、真实 GitLab OAuth2 授权流程对接、回调处理、结果展示（含错误处理）。
**依赖**: Task 1

**实施**:
1. 改造 `gitlab_oauth2_demo/config.py`：
   - 新增 `update_from_dict(d: dict)` 函数：接收前端表单数据更新运行时配置
   - 新增 `is_configured() -> bool`：判断必要凭证是否已配置
   - 新增 `get_summary() -> str`：返回脱敏配置摘要
2. 改造 `gitlab_oauth2_demo/live_flow.py`：
   - 新增 `LiveSession` 类：
     - `__init__(config)`：初始化配置、生成 state
     - `get_authorize_url() -> str`：拼接授权 URL
     - `handle_callback(code, state) -> dict`：校验 state → 用 code 换 token → 调 API → 返回结果
     - `get_result() -> dict`：获取当前状态（waiting/success/error）
   - token 脱敏：前 3 后 2 + `****`
   - 错误封装：网络错误/凭证无效等返回 `{"error": "...", "suggestion": "..."}`
3. 实现 `api_handlers.py` 中的 Live 处理函数：
   - `handle_live_status(handler)`：检查 `config.is_configured()` 返回状态
   - `handle_live_config(handler)`：解析 JSON body → `config.update_from_dict()`
   - `handle_live_authorize(handler)`：创建 `LiveSession`，返回 `authorize_url`
   - `handle_live_result(handler)`：返回当前 Live 会话结果
   - `handle_callback(handler)`：处理 GitLab 回调，提取 code/state，调用 `LiveSession.handle_callback()`，返回友好 HTML 提示"授权完成，请回到控制台"
4. 在 `web_server.py` 注册路由：
   - `GET /api/live/status`
   - `POST /api/live/config`
   - `POST /api/live/authorize`
   - `GET /api/live/result`
   - `GET /callback`（回调）
5. 完善 `static.py` 的 `APP_JS`：
   - Live 视图状态机：
     - 初始加载 `/api/live/status` 判断配置状态
     - 未配置：渲染表单（GitLab 地址、Client ID、Secret[password]、Redirect URI、Scope）
     - 已配置：显示配置摘要 + "开始授权"按钮
     - 授权中：打开新窗口跳转 GitLab，定时轮询 `/api/live/result` 等待完成
     - 成功：展示脱敏 token + 项目列表 + commits 表格
     - 错误：红色提示错误信息 + 排查建议

**文件**:
- `gitlab_oauth2_demo/config.py`（新增 `update_from_dict` / `is_configured` / `get_summary`）
- `gitlab_oauth2_demo/live_flow.py`（新增 `LiveSession` 类）
- `gitlab_oauth2_demo/api_handlers.py`（实现 live 处理函数）
- `gitlab_oauth2_demo/web_server.py`（注册路由）
- `gitlab_oauth2_demo/static.py`（Live 视图 JS）

**验证**:
- `curl http://localhost:5173/api/live/status` 返回 `{"configured": false, ...}`（未配环境变量时）
- `curl -X POST -d '{"base_url":"...", "client_id":"..."}' http://localhost:5173/api/live/config` 返回 `{"ok": true}`
- 配置后 `GET /api/live/status` 返回 `{"configured": true, ...}`
- 浏览器未配凭证时显示表单；填写后显示"开始授权"按钮
- 点击授权后新窗口跳转 GitLab（真实环境）或显示错误提示（无 GitLab 时）
- 错误场景：网络不通时返回明确错误信息和排查建议

---

## 进度

| 任务 | 关联需求 | 状态 |
|------|----------|------|
| Task 0: 项目基础准备 | FR-001, FR-006 | ✅ |
| Task 1: Web 前端控制台 | FR-002, FR-006 | ✅ |
| Task 2: Learn 模式 Web 化 | FR-003 | ✅ |
| Task 3: Simulate 模式 Web 化 | FR-004 | ✅ |
| Task 4: Live 模式 Web 化 | FR-005 | ✅ |
