# GitLab × OAuth2 教学程序

一个用来**从零理解 GitLab 与 OAuth2 协作关系**的 Python 教学程序。

面向对象：之前没接触过 OAuth2、需要搞清楚「三方平台如何通过 OAuth2 接入公司内部 GitLab、拉取用户有权限的项目/仓库/commit」的同学。

## 它解决什么

第三方平台想代表用户访问 GitLab 数据，又不能拿用户的账号密码。OAuth2 就是标准答案：用户只在 GitLab 上登录授权，第三方平台拿到一个**有时效、可撤销、权限受限的 access_token**去调 API。本程序把这套机制拆成三个可运行的模式，让你先懂原理、再看流程、最后连真实 GitLab 跑通。

## 目录结构

```
gitlab_oauth2_demo/
├── __init__.py       包说明
├── __main__.py       命令行入口，分发 learn / simulate / live 三种模式
├── concepts.py       [learn]     纯文字讲解 OAuth2 概念与 GitLab 角色（离线）
├── mock_flow.py      [simulate]  进程内模拟完整授权码流程，逐步打印请求/响应（离线）
├── live_flow.py      [live]      对接真实 GitLab 跑一遍授权码流程并调 API（联网）
└── config.py         live 模式的配置（优先读环境变量）
```

只依赖 **Python 标准库**（`http.server`、`urllib`），无需 `pip install` 任何东西。要求 Python 3.7+。

## 快速启动

仓库根目录提供了启动脚本，等价于 `python -m gitlab_oauth2_demo`，参数原样转发：

**macOS / Linux（`start.sh`）：**

```bash
./start.sh                # 启动 Web 控制台（默认端口 5173）
./start.sh --port 8080    # 指定端口启动 Web 控制台
./start.sh learn          # 等价于 python -m gitlab_oauth2_demo learn
```

**Windows（`start.bat`）：**

```powershell
.\start.bat                # 启动 Web 控制台（默认端口 5173）
.\start.bat --port 8080    # 指定端口启动 Web 控制台
.\start.bat learn          # 等价于 python -m gitlab_oauth2_demo learn
```

启动后在页面顶部点击 **流程图**，可以直接查看 U（用户）、C（第三方平台）、G（GitLab）之间的授权码流程图。

> Windows 上 PowerShell/CMD 无法直接执行 `.sh` 脚本（缺少 shebang 解析），必须使用 `start.bat`，或在 Git Bash / WSL 中运行 `start.sh`。

## 三种模式

推荐学习顺序：**learn → simulate → live**

### 1. learn —— 先懂概念（离线，不联网）

```bash
python -m gitlab_oauth2_demo learn
```

讲清 5 件事：OAuth2 解决的问题、四个角色（并对应到 GitLab 场景里谁是谁）、授权码流程 6 步、GitLab 侧要提供/配置什么、access_token/refresh_token/state/code 各是什么。

### 2. simulate —— 看流程跑一遍（离线，无需凭证/浏览器）

```bash
python -m gitlab_oauth2_demo simulate            # 分步等回车，边看边理解
python -m gitlab_oauth2_demo simulate --no-pause # 一口气跑完
```

程序在内存里用 `FakeGitLab`（同时扮演授权服务器 + 资源服务器）和 `FakeClient`（第三方平台）把授权码流程完整演一遍，逐步打印每个 HTTP 请求/响应并配解说，还包含 state 校验、code 一次性、无效 token 被拒等真实细节。**安全无副作用，可随便跑。**

### 3. live —— 连真实 GitLab（联网，需先配好凭证）

先在 GitLab 注册 OAuth 应用（见下节），拿到凭证后用环境变量传入：

```bash
export GITLAB_BASE_URL="http://gitlab-backup02.xiaopeng.local:18080"
export GITLAB_CLIENT_ID="你的 Application ID"
export GITLAB_CLIENT_SECRET="你的 Secret"
export GITLAB_REDIRECT_URI="http://localhost:8765/callback"
export GITLAB_SCOPE="read_api"

python -m gitlab_oauth2_demo live
```

程序会：拼授权 URL 并尝试打开浏览器 → 你在 GitLab 登录并同意 → 本机回调服务器（stdlib `http.server`）捕获 `code` → 校验 `state` → 用 `code`+`secret` 换 `access_token` → 带 Bearer token 调 `/api/v4/projects` 和 `/api/v4/projects/<id>/repository/commits`，打印你真实的项目和 commit。

> 未配置 `CLIENT_ID`/`CLIENT_SECRET` 时，live 模式会友好提示如何配置，并建议先跑 simulate。

## 在 GitLab 注册 OAuth 应用（live 模式前置）

1. 进入应用注册页（按范围选一处）：
   - 用户级：用户设置 → Applications
   - 群组级：群组 → Settings → Applications
   - 实例级：管理员 Admin Area → Applications（面向全公司的第三方平台通常用这个）
2. 填写：
   - **Name**：应用名字
   - **Redirect URI**：必须与 `GITLAB_REDIRECT_URI` **完全一致**（默认 `http://localhost:8765/callback`）
   - **Scopes**：勾选 `read_api`（够列项目、读 commit）；需要读仓库文件再加 `read_repository`
   - **Confidential**：有后端保管 secret，勾选（保密客户端更安全）
3. 保存后得到 **Application ID**（即 client_id）和 **Secret**（即 client_secret）。

## GitLab 在 OAuth2 中的角色（一句话总结）

同一个 GitLab 同时扮演两个角色：
- **授权服务器**：`/oauth/authorize`（登录+同意）、`/oauth/token`（换令牌）、`/oauth/revoke`（吊销）
- **资源服务器**：`/api/v4/*`（受令牌保护的数据接口）

第三方平台是 **Client**，用户是 **Resource Owner**。核心链路：**Client 把用户送去 GitLab 登录 → GitLab 发 code 回 Client → Client 用 code 私下换 token → Client 拿 token 取数据**。

## 安全提醒

- `client_secret`、`access_token` 属于敏感信息，请用环境变量传入，**不要写死进代码或提交到 git**。
- 程序在终端展示 token/secret 时均已脱敏。
- live 模式的本地回调服务器仅用于捕获一次授权回调，用完即关。

## 更新记录

- v1.0.0：首个版本。提供 learn / simulate / live 三种教学模式，纯标准库实现。
