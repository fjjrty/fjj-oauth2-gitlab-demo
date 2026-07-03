# 功能：GitLab × OAuth2 教学程序（gitlab-oauth2-demo）

## 功能目标

帮助没有 OAuth2 基础的人理解「GitLab 与 OAuth2 的协作关系」，尤其是第三方平台如何通过 OAuth2 接入公司内部 GitLab、拉取用户有权限的项目/仓库/commit。以一个纯标准库的 Python 命令行程序作为教学载体。

## 程序结构

Python 包 `gitlab_oauth2_demo`，命令行入口 `python -m gitlab_oauth2_demo <mode>`，提供三种模式：

- `learn`（对应 `concepts.py`）：离线纯文字讲解。内容涵盖 OAuth2 解决的问题、四个角色（Resource Owner / Client / Authorization Server / Resource Server）及其在 GitLab 场景的对应、授权码流程 6 步、GitLab 侧要提供/配置什么、access_token/refresh_token/state/code 的含义。
- `simulate`（对应 `mock_flow.py`）：离线、进程内模拟。用 `FakeGitLab`（同时扮演授权服务器与资源服务器）和 `FakeClient`（第三方平台）把授权码流程完整演一遍，逐步打印每个 HTTP 请求/响应并配中文解说，含 state 校验、code 一次性、scope 校验、无效 token 被拒等细节。默认分步等回车，`--no-pause` 可一口气跑完。
- `live`（对应 `live_flow.py`）：联网对接真实 GitLab，采用**多用户模型**。核心理念：一个「应用」(client_id/secret，管理员注册一次) 下可以有很多个「用户」各自授权、各自持有独立令牌。Web 控制台 Live 页结构：
  - **应用身份卡**：全局唯一，展示 base_url / client_id / scope / redirect_uri。
  - **「➕ 添加一个用户授权」**：每点一次就新建一个独立的 `LiveSession`（各有独立 `state` 和 `session_id`），开新窗口去 GitLab 授权，可用不同 GitLab 账号模拟不同用户。
  - **已授权用户列表**：每个用户一张卡片，展示各自的 access_token / refresh_token / scope / 过期倒计时 / 静默刷新次数 / 可见项目数，并各自带「换新令牌」「撤销此用户令牌」「展开数据/演示」「移除」按钮。展开后可看该用户可见的项目/commit，并执行星标、临时分支、综合 CRUD 三类写操作演示。
  - **对比表**：并排讲清「直接配 Token vs OAuth2」尤其在多用户场景的差异。
  后端要点：`api_handlers.py` 用 `_live_sessions`（session_id→LiveSession）和 `_live_states`（state→session_id）两个字典管理多会话；`/callback` 按回调里的 `state` 路由到正确的用户会话；所有 live 操作类接口（refresh/revoke/star/branch/full-demo 等）都要求 body 带 `session_id` 定位具体用户。关键动作：
  - **换新令牌**：调 `/oauth/token`（`grant_type=refresh_token`）用该用户的 refresh_token 后台静默换新 access_token，不打扰用户重新登录。
  - **撤销令牌**：调 `/oauth/revoke` 撤销该用户 access_token，随后立刻用它再调一次 API 验证失效（401/403），且不影响其他用户。撤销只设置 `revoked` 标记、不改 `status`。
  - 相关接口：`GET /api/live/users`（列表+应用信息）、`GET /api/live/user?session_id=`（单用户完整数据）、`POST /api/live/authorize`（新增一个用户会话）、`POST /api/live/forget-user`（本地移除一个用户，不影响 GitLab）。
  凭证通过环境变量经 `config.py` 注入，未配置时先显示配置表单。CLI 的 `live` 单用户流程（`LiveSession.run()` 之外的模块级 `run()`）仍保留。

## 关键约束

- 只用 Python 标准库，不引入第三方依赖。
- 敏感信息（client_secret、access_token）只经环境变量传入，终端展示一律脱敏，禁止写死或提交。
- 教学优先：代码带充分中文注释，输出以“请求/响应 + 解说”的形式呈现，便于零基础理解。

## 默认配置

GitLab 地址默认 `http://gitlab-backup02.xiaopeng.local:18080`；默认 scope `read_api`；默认回调 `http://localhost:8765/callback`。均可用环境变量覆盖（`GITLAB_BASE_URL`/`GITLAB_CLIENT_ID`/`GITLAB_CLIENT_SECRET`/`GITLAB_REDIRECT_URI`/`GITLAB_SCOPE`）。

## 维护提醒

修改任一模式的行为、端点、参数或默认值后，需同步更新本提示词与根目录 `README.md`，保持三者描述一致。
