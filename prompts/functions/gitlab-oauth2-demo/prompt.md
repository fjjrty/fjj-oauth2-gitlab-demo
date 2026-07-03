# 功能：GitLab × OAuth2 教学程序（gitlab-oauth2-demo）

## 功能目标

帮助没有 OAuth2 基础的人理解「GitLab 与 OAuth2 的协作关系」，尤其是第三方平台如何通过 OAuth2 接入公司内部 GitLab、拉取用户有权限的项目/仓库/commit。以一个纯标准库的 Python 命令行程序作为教学载体。

## 程序结构

Python 包 `gitlab_oauth2_demo`，命令行入口 `python -m gitlab_oauth2_demo <mode>`，提供三种模式：

- `learn`（对应 `concepts.py`）：离线纯文字讲解。内容涵盖 OAuth2 解决的问题、四个角色（Resource Owner / Client / Authorization Server / Resource Server）及其在 GitLab 场景的对应、授权码流程 6 步、GitLab 侧要提供/配置什么、access_token/refresh_token/state/code 的含义。
- `simulate`（对应 `mock_flow.py`）：离线、进程内模拟。用 `FakeGitLab`（同时扮演授权服务器与资源服务器）和 `FakeClient`（第三方平台）把授权码流程完整演一遍，逐步打印每个 HTTP 请求/响应并配中文解说，含 state 校验、code 一次性、scope 校验、无效 token 被拒等细节。默认分步等回车，`--no-pause` 可一口气跑完。
- `live`（对应 `live_flow.py`）：联网对接真实 GitLab。用 stdlib `http.server` 起本地回调服务器捕获 code，用 `urllib` 向 `/oauth/token` 换 access_token，再带 Bearer token 调 `/api/v4/projects` 与 commits。凭证通过环境变量经 `config.py` 注入，未配置时给出友好提示。授权成功后，Web 控制台的 Live 页额外展示「令牌生命周期」面板（access_token / refresh_token / scope / expires_in 有效期倒计时 / 已静默刷新次数）与「直接配 Token vs OAuth2」对比表，并提供两个动作按钮，用来凸显 OAuth2 与静态 token 的差异：
  - **换新令牌**：调 `/oauth/token`（`grant_type=refresh_token`）用 refresh_token 在后台静默换一张新的 access_token，不打扰用户重新登录，展示令牌自动续期。
  - **撤销令牌**：调 `/oauth/revoke` 撤销当前 access_token，随后立刻用该 token 再调一次 API，验证其失效（401/403），展示令牌可随时精确吊销。撤销只设置 `revoked` 标记、不改 `status`，结果面板仍可渲染。

## 关键约束

- 只用 Python 标准库，不引入第三方依赖。
- 敏感信息（client_secret、access_token）只经环境变量传入，终端展示一律脱敏，禁止写死或提交。
- 教学优先：代码带充分中文注释，输出以“请求/响应 + 解说”的形式呈现，便于零基础理解。

## 默认配置

GitLab 地址默认 `http://gitlab-backup02.xiaopeng.local:18080`；默认 scope `read_api`；默认回调 `http://localhost:8765/callback`。均可用环境变量覆盖（`GITLAB_BASE_URL`/`GITLAB_CLIENT_ID`/`GITLAB_CLIENT_SECRET`/`GITLAB_REDIRECT_URI`/`GITLAB_SCOPE`）。

## 维护提醒

修改任一模式的行为、端点、参数或默认值后，需同步更新本提示词与根目录 `README.md`，保持三者描述一致。
