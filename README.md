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

只用这一个脚本：

```powershell
.\start.bat
```

启动后访问：

```text
http://localhost:5173
```

停止服务可以按 `Ctrl+C`，也可以点击页面右上角的“停止服务”。如果你是双击 `start.bat` 打开的窗口，Windows 可能会拦截 Ctrl+C，这时直接用页面按钮更直观。

页面顶部提供几个入口：

- **流程图**：看 U（用户）、C（第三方平台）、G（GitLab）之间的授权码流程。
- **Learn**：看 OAuth2 和 GitLab 角色说明。
- **Simulate**：离线模拟完整授权码流程。
- **Live**：填写 GitLab OAuth 应用信息，连接真实 GitLab 跑授权。

## GitLab 应用配置

在 GitLab 里创建 OAuth 应用后，把信息填到 Web 控制台的 Live 页面。

创建应用时建议这样填：

- **Name / 名称**：例如 `OAuth2 Demo`
- **Redirect URI / 重定向 URI**：`http://localhost:5173/callback`
- **Scopes / 范围**：勾选 `api`、`read_user`、`read_repository`、`write_repository`
- **Confidential / 机密**：勾选

保存后 GitLab 会给出：

- **Application ID**：填到页面的 `Client ID`
- **Secret**：填到页面的 `Client Secret`

`code` 和 `access_token` 不需要手动复制。点击授权后，GitLab 会把 `code` 回调到 `http://localhost:5173/callback`，程序再用 `code + client_secret` 换 `access_token`。授权成功后页面会展示当前用户、全部项目、分支列表、仓库目录样例，并提供三类写操作演示：

- “星标项目 → 取消星标”，验证 API 写权限。
- “创建临时分支 → 删除临时分支”，验证仓库分支操作权限。
- “综合 CRUD 演示”，先创建临时群组、临时项目、临时分支、仓库文件、Issue、Issue 评论、Tag、Merge Request，并展示临时资源 ID；随后由你点击“立即删除临时资源”触发删除。

## OAuth2 与「直接配 Token」的区别（Live 页面重点演示）

很多人第一次看会觉得「OAuth2 不就是拿到一个 token 去调 API 吗，和我手动配一个 Personal Access Token 有啥区别？」。Live 页面在授权成功后专门用「令牌生命周期」面板 + 对比表把差异摆出来：

- **令牌生命周期面板**：展示 `access_token`、`refresh_token`、`token_type`、`scope`、`expires_in`，以及一个实时的**过期倒计时**和**已静默刷新次数**——静态 PAT 根本没有这些概念。
- **🔄 换新令牌**：用 `refresh_token` 在后台向 `/oauth/token`（`grant_type=refresh_token`）换一张新的 `access_token`。你会看到 token 变了，**但没有让你重新登录**——这就是 OAuth2 令牌能自动续期、静态 token 做不到的地方。
- **🚫 撤销令牌**：调 `/oauth/revoke` 撤销当前令牌，程序随即用这张 token 再调一次 API，让你亲眼看到它返回 401/403 失效。静态 token 想止损只能去后台手动删。

一句话记忆：**静态 Token 是「一次生成、长期不变、手动管理」；OAuth2 令牌是「授权下发、短时有效、可自动续期、可随时精确吊销，用户全程不接触令牌」。**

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

- v1.3.0：Live 页面授权成功后新增「令牌生命周期」面板（access_token / refresh_token / scope / 有效期倒计时 / 静默刷新次数）与「直接配 Token vs OAuth2」对比表；新增“🔄 换新令牌”（refresh_token 后台续期）和“🚫 撤销令牌”（/oauth/revoke 后立即验证失效）两个按钮，直观呈现 OAuth2 与静态 token 的核心差异。
- v1.2.1：新增页面右上角“停止服务”按钮，避免 Windows 下 Ctrl+C 不好终止的问题。
- v1.2.0：Live 页面新增综合 CRUD 演示，覆盖临时群组/项目/分支/文件/Issue/Tag/MR；创建和删除拆成两个按钮，便于观察 OAuth2 写操作过程。
- v1.1.0：统一为 `start.bat` 一个启动入口，所有功能都在 Web 控制台里使用。
- v1.0.0：首个版本。提供 OAuth2 概念讲解、流程模拟和真实 GitLab 授权演示。
