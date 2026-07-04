# GitLab × OAuth2 教学程序

一个用来**从零理解 GitLab 与 OAuth2 协作关系**的 Python 教学程序。

面向对象：之前没接触过 OAuth2、需要搞清楚「三方平台如何通过 OAuth2 接入公司内部 GitLab、拉取用户有权限的项目/仓库/commit」的同学。

## 它解决什么

第三方平台想代表用户访问 GitLab 数据，又不能拿用户的账号密码。OAuth2 就是标准答案：用户只在 GitLab 上登录授权，第三方平台拿到一个**有时效、可撤销、权限受限的 access_token**去调 API。

本程序统一为一个 Web 控制台：启动一次，在页面里看概念、看流程图、跑模拟流程、对接真实 GitLab。

## 目录结构

```
gitlab_oauth2_demo/
├── __init__.py       包说明
├── __main__.py       Web 控制台入口
├── concepts.py       OAuth2 概念讲解内容
├── mock_flow.py      内存模拟授权码流程
├── live_flow.py      真实 GitLab 授权与 API 调用逻辑
├── config.py         GitLab OAuth 配置（优先读环境变量）
├── api_handlers.py   Web 控制台 API
├── web_server.py     标准库 HTTP 服务
└── static.py         内嵌前端页面
```

只依赖 **Python 标准库**（`http.server`、`urllib`），无需 `pip install` 任何东西。要求 Python 3.7+。

## 快速启动

Windows：

```powershell
.\start.bat
```

macOS：

```bash
chmod +x ./start-mac.sh
./start-mac.sh
```

启动后访问：

```text
http://localhost:5173
```

停止服务可以按 `Ctrl+C`，也可以点击页面右上角的“停止服务”。如果你是双击 `start.bat` 打开的窗口，Windows 可能会拦截 Ctrl+C，这时直接用页面按钮更直观。

页面按照新手真正的理解顺序组织：

- **关系全景**：先看用户、第三方平台、GitLab 与“GitLab 应用”的关系和完整流程图；点击第 3 步标题里的“code”可弹出卡片理解授权码的来源和作用。
- **我是用户**：代入普通用户，理解自己会看到什么、需要判断什么。
- **我是管理员**：区分 GitLab 管理员和平台管理员的配置、开发与安全责任。
- **动手演练**：无需账号，逐步观察授权码流程中的真实请求与响应结构。
- **连接 GitLab**：登记一个应用，让多个用户分别授权，观察独立令牌的刷新与撤销。

## GitLab 应用配置

在 GitLab 里创建 OAuth 应用后，把信息填到 Web 控制台的 Live 页面。

创建应用时建议这样填：

- **Name / 名称**：例如 `OAuth2 Demo`
- **Redirect URI / 重定向 URI**：`http://localhost:5173/callback`
- **Scopes / 范围**：教学入门建议先勾选 `read_api`、`read_user`、`read_repository`；只有确实需要写入时再增加 `write_repository` 或权限更宽的 `api`
- **Confidential / 机密**：勾选

保存后 GitLab 会给出：

- **Application ID**：填到页面的 `Client ID`
- **Secret**：填到页面的 `Client Secret`

`code` 和 `access_token` 不需要手动复制。点击授权后，GitLab 会把 `code` 回调到 `http://localhost:5173/callback`，程序再用 `code + client_secret` 换 `access_token`。

## Live 页面：一个应用，多个用户（OAuth2 多用户演示）

这是 Live 页面的核心，专门用来让你**真正感受到 OAuth2 的价值**——它是为「一个平台代表很多个用户、安全地访问各自数据」而生的。

页面结构：

- **应用身份卡（全局唯一）**：展示 `base_url` / `client_id` / `scope` / `redirect_uri`。**整个公司只注册这一个应用，由平台管理员生成一次**，全体用户共用它的身份。不是每个用户各建一个应用。
- **➕ 添加一个用户授权**：每点一次，就模拟「又一个用户」用自己的 GitLab 账号来授权（会开新窗口，可换不同 GitLab 账号登录）。授权完成后该用户自动出现在下方列表。
- **已授权用户列表**：每个用户一张独立卡片，展示**各自互不相同的令牌**（access_token / refresh_token / scope / 过期倒计时 / 静默刷新次数 / 可见项目数），并各自带操作按钮：
  - **🔄 换新令牌**：用该用户的 `refresh_token` 后台静默换新 access_token，**不用重新登录**。
  - **🚫 撤销此用户令牌**：调 `/oauth/revoke` 只吊销这一个用户，随即用它再调一次 API 验证 401/403 失效，**其他用户完全不受影响**。
  - **📂 展开数据/演示**：看该用户有权限的项目/commit，并用它的令牌执行「星标→取消星标」「建临时分支→删除」「综合 CRUD」三类可回滚写操作演示。
  - **移除**：本地忘记该用户会话（不影响 GitLab）。

**为什么这样才有感？** 单机拿自己一个 token 看自己的数据，和配一个 PAT 确实没区别。但当你在列表里加到 3~5 个用户，看到「一个应用下，每个人一张独立、短命、可单独吊销的令牌」，就能体会到：换成 PAT，这意味着要让每个人手动生成密钥再复制发给平台——又麻烦又危险。

一句话记忆：**静态 Token 是「每人一串、长期不变、手动管理、分不清归属」；OAuth2 是「一个应用 + 每人点一下同意 → 每人一张短时有效、可自动续期、可按人精确吊销、用户全程不接触的令牌」。**

## GitLab 在 OAuth2 中的角色

同一个 GitLab 同时扮演两个角色：

- **授权服务器**：`/oauth/authorize`（登录+同意）、`/oauth/token`（换令牌）、`/oauth/revoke`（吊销）
- **资源服务器**：`/api/v4/*`（受令牌保护的数据接口）

第三方平台是 **Client**，用户是 **Resource Owner**。核心链路：**Client 把用户送去 GitLab 登录 → GitLab 发 code 回 Client → Client 用 code 私下换 token → Client 拿 token 取数据**。

## 安全提醒

- `client_secret`、`access_token` 属于敏感信息，不要写死进代码或提交到 git。
- 程序在页面和终端展示 token/secret 时均会脱敏。
- Web 控制台只在本机学习演示使用，真实生产系统应使用正式域名和 HTTPS 回调地址。

## 更新记录

- v2.0.1：新增 `start-mac.sh`，支持 macOS 直接启动 Web 控制台，并自动选择 Python 3.7+。
- v2.0.0：**Live 页面重构为多用户模型**。从「全局单会话」改为「一个应用（client_id）+ 多个独立用户会话」：新增应用身份卡、「➕ 添加用户授权」、已授权用户列表（每人一张卡片、各自独立令牌与操作）。后端用 `_live_sessions`/`_live_states` 管理多会话，`/callback` 按 `state` 路由到对应用户，所有 live 操作接口改为按 `session_id` 定位用户；新增 `/api/live/users`、`/api/live/user`、`/api/live/forget-user` 接口。每个用户卡片支持换新令牌、按人精确撤销、展开查看各自数据与写操作演示，直观呈现 OAuth2「多用户」相对静态 Token 的价值。
- v1.3.0：Live 页面授权成功后新增「令牌生命周期」面板（access_token / refresh_token / scope / 有效期倒计时 / 静默刷新次数）与「直接配 Token vs OAuth2」对比表；新增“🔄 换新令牌”（refresh_token 后台续期）和“🚫 撤销令牌”（/oauth/revoke 后立即验证失效）两个按钮，直观呈现 OAuth2 与静态 token 的核心差异。
- v1.2.1：新增页面右上角“停止服务”按钮，避免 Windows 下 Ctrl+C 不好终止的问题。
- v1.2.0：Live 页面新增综合 CRUD 演示，覆盖临时群组/项目/分支/文件/Issue/Tag/MR；创建和删除拆成两个按钮，便于观察 OAuth2 写操作过程。
- v1.1.0：统一为 `start.bat` 一个启动入口，所有功能都在 Web 控制台里使用。
- v1.0.0：首个版本。提供 OAuth2 概念讲解、流程模拟和真实 GitLab 授权演示。
