# 技术设计

## 需求追溯

| 需求 | 验收标准 | 设计方案 |
|------|----------|----------|
| FR-001 一键启动 Web 服务 | AC1.1 执行无参命令启动 HTTP 服务 | 改造 `__main__.py`：无参数时调用 `web_server.start()`，基于 `http.server` 启动服务，默认端口 5173 |
| | AC1.2 自动打开浏览器 | 服务启动后调用 `webbrowser.open(f"http://localhost:{port}")` |
| | AC1.3 支持 `--port` 参数 | `argparse` 解析 `--port`，传入 `start(port=...)` |
| | AC1.4 端口占用时明确报错 | 捕获 `OSError`（errno 98/48），打印端口占用提示后 `sys.exit(1)` |
| FR-002 Web 前端控制台 | AC2.1 根路径展示三模式导航 | 内嵌 SPA HTML，首页三个卡片按 learn→simulate→live 顺序排列，标注推荐顺序 |
| | AC2.2 点击切换无需刷新 | 前端 JS 通过 `fetch()` 调后端 API 获取内容，DOM 动态替换，SPA 路由 |
| | AC2.3 任意模式可返回/切换 | 顶部固定导航栏，三模式 tab 可随时切换 |
| FR-003 Learn 模式 Web 化 | AC3.1 展示五大知识点 | 后端 API `/api/learn` 返回结构化 JSON（5 个 section），复用 `concepts.py` 内容 |
| | AC3.2 分节展示，可折叠 | 前端用 `<details>` + JS 实现手风琴/折叠面板，带侧边目录 |
| FR-004 Simulate 模式 Web 化 | AC4.1 起始状态 + 下一步按钮 | 后端 API `/api/simulate/start` 返回初始状态；`/api/simulate/step` 返回每步数据 |
| | AC4.2 展示 HTTP 请求/响应及解说 | 每步 JSON 包含 `request`、`response`、`explanation` 字段，前端格式化渲染 |
| | AC4.3 一口气跑完模式 | `/api/simulate/all` 一次返回全部步骤数组，前端自动播放（setInterval 逐步展示） |
| | AC4.4 完成状态摘要 | 最后一步返回 `summary` 字段，含 state 校验、code 一次性、无效 token 结论 |
| FR-005 Live 模式 Web 化 | AC5.1 未配凭证时展示表单 | `/api/live/status` 返回配置状态；未配时前端渲染表单，POST `/api/live/config` 提交 |
| | AC5.2 已配凭证展示开始授权按钮 | `/api/live/authorize` 返回授权 URL，前端新窗口打开 GitLab 授权页 |
| | AC5.3 回调完成后展示数据 | 回调路由 `/callback` 捕获 code→换 token→调 API；`/api/live/result` 返回项目 + commits |
| | AC5.4 错误时展示排查建议 | API 返回 `{"error": "...", "suggestion": "..."}` 结构，前端红色提示渲染 |
| FR-006 纯标准库约束 | AC6.1 无需 pip install | 仅使用 `http.server`、`urllib`、`json`、`threading`、`webbrowser`、`argparse`、`secrets` 等标准库 |
| | AC6.2 静态资源内嵌 | HTML/CSS/JS 以 Python 字符串常量存放在 `static.py` 模块中，由 HTTP handler 直接返回 |

## 架构设计

```mermaid
graph TB
    subgraph Browser["浏览器 (SPA)"]
        UI[前端控制台<br/>HTML/CSS/JS]
    end

    subgraph PythonServer["Python HTTP Server (localhost:5173)"]
        Router[请求路由器<br/>WebHandler]
        Static[静态资源<br/>static.py]
        APILearn["/api/learn"]
        APISim["/api/simulate/*"]
        APILive["/api/live/*"]
        Callback["/callback"]
    end

    subgraph CoreLogic["核心逻辑层（复用现有模块）"]
        Concepts[concepts.py<br/>概念数据提取]
        MockFlow[mock_flow.py<br/>模拟流程引擎]
        LiveFlow[live_flow.py<br/>真实授权流程]
        Config[config.py<br/>凭证管理]
    end

    subgraph External["外部系统"]
        GitLab[GitLab Server<br/>OAuth2 + API]
    end

    UI -->|fetch /api/*| Router
    Router --> Static
    Router --> APILearn
    Router --> APISim
    Router --> APILive
    Router --> Callback

    APILearn --> Concepts
    APISim --> MockFlow
    APILive --> LiveFlow
    APILive --> Config
    Callback --> LiveFlow
    LiveFlow -->|HTTP| GitLab
```

### 关键设计决策

| 决策 | 选择 | 理由 |
|------|------|------|
| HTTP 框架 | `http.server.HTTPServer` | FR-006 要求纯标准库，不可用 Flask/FastAPI |
| 前端方案 | 内嵌原生 HTML/CSS/JS | FR-006 不允许 CDN 和 npm 依赖 |
| 前后端通信 | JSON RESTful API | 前端 `fetch()` + 后端 JSON 响应，无模板渲染 |
| 前端存储位置 | `static.py` 模块（字符串常量） | 避免文件系统路径问题，打包即可用 |
| 模拟流程状态管理 | 服务端 session（内存字典） | 支持多客户端独立分步操作 |
| Live 回调处理 | 复用同一 HTTP Server 的 `/callback` 路由 | 不需要额外启动第二个端口的回调服务器 |

## API 设计

### 静态资源

| 路径 | 方法 | 说明 |
|------|------|------|
| `GET /` | GET | 返回 SPA 主页面 HTML |
| `GET /static/style.css` | GET | 返回样式表 |
| `GET /static/app.js` | GET | 返回前端 JS |

### Learn API

| 端点 | 方法 | 描述 | 响应 |
|------|------|------|------|
| `/api/learn` | GET | 获取全部概念讲解内容 | `{ "sections": [{"title": "...", "content": "..."}] }` |

### Simulate API

| 端点 | 方法 | 描述 | 请求/响应 |
|------|------|------|-----------|
| `/api/simulate/start` | POST | 创建模拟会话 | 响应: `{ "session_id": "...", "total_steps": 6, "current_step": 0 }` |
| `/api/simulate/step` | POST | 执行下一步 | 请求: `{ "session_id": "..." }` 响应: `{ "step": 1, "actor": "...", "title": "...", "request": "...", "response": "...", "explanation": "...", "done": false }` |
| `/api/simulate/all` | POST | 一次获取全部步骤 | 响应: `{ "session_id": "...", "steps": [...], "summary": "..." }` |

### Live API

| 端点 | 方法 | 描述 | 请求/响应 |
|------|------|------|-----------|
| `/api/live/status` | GET | 获取当前凭证配置状态 | 响应: `{ "configured": bool, "config_summary": "..." }` |
| `/api/live/config` | POST | 前端提交凭证配置 | 请求: `{ "base_url": "...", "client_id": "...", "client_secret": "...", "redirect_uri": "...", "scope": "..." }` 响应: `{ "ok": true }` |
| `/api/live/authorize` | POST | 获取授权 URL + 启动回调监听 | 响应: `{ "authorize_url": "...", "state": "..." }` |
| `/api/live/result` | GET | 获取授权完成后的结果 | 响应: `{ "status": "waiting|success|error", "token_masked": "...", "projects": [...], "commits": [...] }` 或 `{ "status": "error", "error": "...", "suggestion": "..." }` |
| `GET /callback` | GET | GitLab 授权回调（浏览器重定向） | 返回 HTML 提示页面，后端内部处理 code→token→API 调用 |

### 状态码规约

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 路由不存在 |
| 500 | 服务端内部错误（附 error+suggestion） |

## 文件结构

```
gitlab_oauth2_demo/
├── __init__.py            # 包说明（保持）
├── __main__.py            # 入口改造：无参→启动 Web；保留 learn/simulate/live 子命令兼容
├── concepts.py            # [保持] 概念讲解数据源，新增 get_sections() 返回结构化数据
├── mock_flow.py           # [保持] 模拟流程引擎，新增 SimulationSession 类支持分步调用
├── live_flow.py           # [保持] 真实授权流程，新增 LiveSession 类封装状态
├── config.py              # [保持] 凭证配置，新增 update_from_dict() 支持前端提交
├── web_server.py          # [新增] HTTP 服务器 + 路由分发
├── api_handlers.py        # [新增] API 端点处理逻辑（learn/simulate/live）
└── static.py              # [新增] 内嵌 HTML/CSS/JS 静态资源字符串
```

### 新增文件职责

| 文件 | 职责 | 核心类/函数 |
|------|------|-------------|
| `web_server.py` | HTTP 服务启动、路由分发、端口管理 | `start(port=5173)`、`WebHandler(BaseHTTPRequestHandler)` |
| `api_handlers.py` | 各 API 端点业务逻辑 | `handle_learn()`、`handle_simulate_start()`、`handle_simulate_step()`、`handle_live_status()` 等 |
| `static.py` | 内嵌前端代码（HTML/CSS/JS 字符串常量） | `INDEX_HTML`、`STYLE_CSS`、`APP_JS` |

### 现有模块改造

| 文件 | 改造内容 |
|------|----------|
| `__main__.py` | 无参数时调用 `web_server.start()`，保留原有子命令作为 fallback |
| `concepts.py` | 新增 `get_sections() -> list[dict]`，将打印内容转为结构化数据返回 |
| `mock_flow.py` | 新增 `SimulationSession` 类：`__init__()` 初始化状态、`next_step() -> dict` 逐步执行、`run_all() -> list[dict]` 全部执行 |
| `live_flow.py` | 新增 `LiveSession` 类：管理单次授权流程状态（state、token、结果） |
| `config.py` | 新增 `update_from_dict(d: dict)` 允许运行时更新配置（前端表单提交） |

## 前端 SPA 设计

### 页面结构

```
┌─────────────────────────────────────────────────┐
│  导航栏: [Learn] [Simulate] [Live]    标题      │
├─────────────────────────────────────────────────┤
│                                                 │
│  内容区域（根据当前模式动态切换）                  │
│                                                 │
│  - Learn: 折叠面板列表                           │
│  - Simulate: 步骤卡片 + 控制按钮                 │
│  - Live: 配置表单 / 授权流程 / 结果展示           │
│                                                 │
└─────────────────────────────────────────────────┘
```

### 前端路由（Hash 路由）

| Hash | 视图 |
|------|------|
| `#/` 或 `#/home` | 首页三卡片 |
| `#/learn` | Learn 模式 |
| `#/simulate` | Simulate 模式 |
| `#/live` | Live 模式 |

### 交互流程

**Simulate 模式状态机：**
```mermaid
stateDiagram-v2
    [*] --> Idle: 进入页面
    Idle --> StepMode: 点击"开始分步"
    Idle --> AutoMode: 点击"一口气跑完"
    StepMode --> StepMode: 点击"下一步" (step < total)
    StepMode --> Complete: step == total
    AutoMode --> Complete: 自动播放完毕
    Complete --> Idle: 点击"重新开始"
```

## 会话管理

模拟流程需要服务端维护状态（当前执行到第几步），设计如下：

- 使用内存字典 `_sessions: dict[str, SimulationSession]` 存储
- `session_id` 由 `secrets.token_hex(8)` 生成
- 会话 5 分钟无操作自动清理（定时器线程）
- 不需要 Cookie，session_id 通过 JSON body 传递

## 安全考量

| 风险点 | 缓解措施 |
|--------|----------|
| Live 模式 client_secret 传输 | 仅在本机 localhost 传输，不暴露到外网；前端表单使用 `type="password"` |
| token 展示 | API 返回脱敏 token（前3后2 + `****`） |
| 回调 CSRF | 使用 `state` 参数校验，与会话绑定 |
| 会话内存泄漏 | 定时器清理过期会话 |
| 端口冲突 | Live 模式回调复用主服务端口的 `/callback` 路由，不再额外开 8765 端口 |

## 兼容性设计

保留原有 CLI 子命令：

```bash
python -m gitlab_oauth2_demo              # 新行为：启动 Web 服务
python -m gitlab_oauth2_demo --port 8080  # 指定端口启动
python -m gitlab_oauth2_demo learn        # 兼容：原有 CLI 输出
python -m gitlab_oauth2_demo simulate     # 兼容：原有 CLI 输出
python -m gitlab_oauth2_demo live         # 兼容：原有 CLI 输出
```
