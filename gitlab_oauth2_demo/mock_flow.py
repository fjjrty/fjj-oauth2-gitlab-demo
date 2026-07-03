"""
mock_flow.py —— 在本机进程内「模拟」完整的 OAuth2 授权码流程（不联网、无需浏览器、无需真实凭证）

目的：让你【亲眼看到】第三方平台(Client)、用户(Resource Owner)、GitLab(授权服务器+资源服务器)
之间来回传的每一个 HTTP 请求和响应长什么样。这里没有任何真实网络，全部是内存里的假对象，
所以你可以随便跑、随便看，安全无风险。

我们用一个 FakeGitLab 类来扮演「授权服务器 + 资源服务器」，
用一个 FakeClient 类来扮演「第三方平台」，
再用脚本把授权码流程的 6 步一步步驱动起来，每一步都打印请求/响应并配解说。
"""

import secrets
import time
import urllib.parse

# ---------------------------------------------------------------------------
# 打印小工具
# ---------------------------------------------------------------------------

STEP_BAR = "─" * 72


def _step(n: int, actor: str, title: str) -> None:
    print()
    print(STEP_BAR)
    print(f"【第 {n} 步】{actor}  ——  {title}")
    print(STEP_BAR)


def _note(text: str) -> None:
    """解说文字。"""
    for line in text.strip("\n").split("\n"):
        print(f"  解说> {line}")


def _http(direction: str, text: str) -> None:
    """打印一条模拟的 HTTP 报文。direction 例如 '➜ 请求' 或 '⬅ 响应'。"""
    print(f"  {direction}:")
    for line in text.strip("\n").split("\n"):
        print(f"      {line}")


def _pause(interactive: bool) -> None:
    """交互模式下等用户回车，非交互模式下直接跳过（便于自动化/CI 运行）。"""
    if interactive:
        try:
            input("\n  (按回车看下一步) ")
        except (EOFError, KeyboardInterrupt):
            pass


# ---------------------------------------------------------------------------
# 扮演 GitLab：既是授权服务器（/oauth/*），又是资源服务器（/api/v4/*）
# ---------------------------------------------------------------------------

class FakeGitLab:
    """一个极简的假 GitLab，只实现教学需要的几个端点，逻辑贴近真实 GitLab 行为。"""

    def __init__(self) -> None:
        # GitLab 管理员注册第三方平台后，记录这一对凭证（这里预置好，模拟“已注册”）
        self.registered_client_id = "demo-client-id-123456"
        self.registered_client_secret = "demo-client-secret-abcdef"  # noqa: S105 (教学假值)
        self.registered_redirect_uri = "http://third-party.example.com/oauth/callback"

        # 运行期状态
        self._issued_codes: dict = {}    # code -> 元数据
        self._issued_tokens: dict = {}   # access_token -> 元数据

        # 假的用户数据（资源服务器要返回的东西）
        self._fake_projects = [
            {"id": 101, "name": "payment-service", "path_with_namespace": "team-a/payment-service"},
            {"id": 102, "name": "user-center", "path_with_namespace": "team-a/user-center"},
        ]
        self._fake_commits = {
            101: [
                {"id": "a1b2c3d", "title": "feat: 接入对账接口", "author_name": "张三"},
                {"id": "e4f5g6h", "title": "fix: 修复金额精度", "author_name": "李四"},
            ],
        }

    # --- 授权端点：GET /oauth/authorize -----------------------------------
    def oauth_authorize(self, params: dict, user_approves: bool) -> dict:
        """
        用户带着 client_id/redirect_uri/scope/state 来到这个端点。
        真实 GitLab 会：校验 client_id、要求用户登录、展示授权同意页。
        这里我们模拟“用户已登录并点了同意”，然后签发一次性 code 并重定向回去。
        """
        # 校验 client_id、redirect_uri 是否是注册过的（真实 GitLab 也会严格校验）
        if params.get("client_id") != self.registered_client_id:
            return {"error": "invalid_client", "status": 401}
        if params.get("redirect_uri") != self.registered_redirect_uri:
            return {"error": "invalid_redirect_uri", "status": 400}
        if params.get("response_type") != "code":
            return {"error": "unsupported_response_type", "status": 400}

        if not user_approves:
            # 用户点了“拒绝”，GitLab 会带 error 重定向回去
            return {
                "redirect_to": f"{params['redirect_uri']}?error=access_denied&state={params.get('state','')}",
                "status": 302,
            }

        # 用户同意 -> 生成一次性授权码，记录它对应的 client 和 scope
        code = "AUTHCODE-" + secrets.token_hex(8)
        self._issued_codes[code] = {
            "client_id": params["client_id"],
            "redirect_uri": params["redirect_uri"],
            "scope": params.get("scope", ""),
            "expires_at": time.time() + 60,  # code 短时效
            "used": False,
        }
        # 带着 code 和原样的 state 重定向回第三方平台
        redirect = f"{params['redirect_uri']}?code={code}&state={params.get('state','')}"
        return {"redirect_to": redirect, "status": 302, "_code": code}

    # --- 令牌端点：POST /oauth/token --------------------------------------
    def oauth_token(self, body: dict) -> dict:
        """
        第三方平台后台带着 code + client_id + client_secret 来换 access_token。
        真实 GitLab 会校验：client_secret 是否正确、code 是否有效/未过期/未用过。
        """
        if body.get("grant_type") != "authorization_code":
            return {"error": "unsupported_grant_type", "status": 400}
        # 校验客户端身份（secret 只在后台出现，这是授权码模式更安全的关键）
        if (body.get("client_id") != self.registered_client_id
                or body.get("client_secret") != self.registered_client_secret):
            return {"error": "invalid_client", "status": 401}

        code = body.get("code")
        meta = self._issued_codes.get(code)
        if not meta:
            return {"error": "invalid_grant", "error_description": "code 不存在", "status": 400}
        if meta["used"]:
            return {"error": "invalid_grant", "error_description": "code 已被使用", "status": 400}
        if time.time() > meta["expires_at"]:
            return {"error": "invalid_grant", "error_description": "code 已过期", "status": 400}
        if body.get("redirect_uri") != meta["redirect_uri"]:
            return {"error": "invalid_grant", "error_description": "redirect_uri 不一致", "status": 400}

        # 校验通过 -> code 作废，签发 access_token（+refresh_token）
        meta["used"] = True
        access_token = "ACCESS-" + secrets.token_hex(12)
        refresh_token = "REFRESH-" + secrets.token_hex(12)
        self._issued_tokens[access_token] = {
            "scope": meta["scope"],
            "expires_at": time.time() + 7200,
        }
        return {
            "status": 200,
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": 7200,
            "refresh_token": refresh_token,
            "scope": meta["scope"],
        }

    # --- 资源端点：GET /api/v4/projects -----------------------------------
    def api_projects(self, bearer_token: str) -> dict:
        """受令牌保护的数据接口。校验 token 有效且 scope 足够，才返回数据。"""
        meta = self._issued_tokens.get(bearer_token)
        if not meta:
            return {"error": "401 Unauthorized", "status": 401}
        if time.time() > meta["expires_at"]:
            return {"error": "401 Unauthorized (token expired)", "status": 401}
        if "read_api" not in meta["scope"] and "api" not in meta["scope"]:
            return {"error": "403 Forbidden (scope 不足)", "status": 403}
        return {"status": 200, "data": self._fake_projects}

    # --- 资源端点：GET /api/v4/projects/<id>/repository/commits -----------
    def api_commits(self, bearer_token: str, project_id: int) -> dict:
        meta = self._issued_tokens.get(bearer_token)
        if not meta:
            return {"error": "401 Unauthorized", "status": 401}
        return {"status": 200, "data": self._fake_commits.get(project_id, [])}


# ---------------------------------------------------------------------------
# 扮演第三方平台（Client）
# ---------------------------------------------------------------------------

class FakeClient:
    """第三方平台。它保管 client_id/secret，负责发起授权、换 token、调 API。"""

    def __init__(self, gitlab: FakeGitLab) -> None:
        self.gitlab = gitlab
        # 第三方平台注册后从 GitLab 拿到的凭证（与 FakeGitLab 里预置的一致）
        self.client_id = gitlab.registered_client_id
        self.client_secret = gitlab.registered_client_secret
        self.redirect_uri = gitlab.registered_redirect_uri
        self.state = None            # 本次流程生成的防伪随机串
        self.access_token = None     # 换到的令牌

    def build_authorize_url(self) -> str:
        """第 1 步：拼出把用户送去 GitLab 的授权 URL。"""
        self.state = secrets.token_urlsafe(8)
        query = urllib.parse.urlencode({
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "read_api",
            "state": self.state,
        })
        return f"http://<gitlab>/oauth/authorize?{query}"


# ---------------------------------------------------------------------------
# 用脚本把 6 步驱动起来，边跑边解说
# ---------------------------------------------------------------------------

def run(interactive: bool = True) -> None:
    print()
    print("=" * 72)
    print("  OAuth2 授权码流程 · 本机模拟（全部在内存里，不联网、无需真实凭证）")
    print("=" * 72)
    _note(
        "角色对照：\n"
        "  FakeClient  = 第三方平台(Client)\n"
        "  用户         = Resource Owner（你会看到“用户点同意”）\n"
        "  FakeGitLab  = GitLab，既当授权服务器(/oauth/*)又当资源服务器(/api/v4/*)"
    )

    gitlab = FakeGitLab()
    client = FakeClient(gitlab)

    _note(
        "\n【前置】GitLab 管理员已给第三方平台注册好应用，双方约定了这对凭证：\n"
        f"  client_id     = {gitlab.registered_client_id}\n"
        f"  client_secret = {gitlab.registered_client_secret}   (只有第三方平台后台知道)\n"
        f"  redirect_uri  = {gitlab.registered_redirect_uri}"
    )
    _pause(interactive)

    # ---- 第 1 步：Client 生成授权 URL，把用户送去 GitLab ----
    _step(1, "第三方平台(Client)", "拼出授权 URL，把用户重定向到 GitLab 登录页")
    authorize_url = client.build_authorize_url()
    _http("➜ 浏览器将访问(302 跳转到)", f"GET {authorize_url}")
    _note(
        "注意 response_type=code 表示走“授权码模式”；\n"
        f"state={client.state} 是随机防伪串，稍后要原样校验；\n"
        "scope=read_api 表示只申请“只读 API”权限（够列项目/读 commit）。"
    )
    _pause(interactive)

    # 解析出 query 参数，交给 GitLab 的授权端点处理
    authorize_params = dict(urllib.parse.parse_qsl(authorize_url.split("?", 1)[1]))

    # ---- 第 2 步：用户在 GitLab 上登录并同意 ----
    _step(2, "用户(Resource Owner) @ GitLab", "在 GitLab 页面登录 + 点“同意授权”")
    _note(
        "用户此刻在 GitLab 自己的页面输账号密码 —— 第三方平台全程看不到密码。\n"
        "GitLab 展示：“某平台想以只读方式访问你的 API，是否同意？” 用户点了【同意】。"
    )
    _pause(interactive)

    # ---- 第 3 步：GitLab 签发 code 并重定向回 Client ----
    _step(3, "GitLab(授权服务器)", "签发一次性授权码 code，302 重定向回第三方平台")
    authz = gitlab.oauth_authorize(authorize_params, user_approves=True)
    _http("⬅ GitLab 响应", f"HTTP 302 Found\nLocation: {authz['redirect_to']}")
    issued_code = authz["_code"]
    _note(
        f"GitLab 生成了 code={issued_code}（一次性、约60秒过期，本身不能拿数据）。\n"
        "它把 code 和原样的 state 拼在 redirect_uri 后面，让浏览器跳回第三方平台。"
    )
    _pause(interactive)

    # ---- Client 收到回调，先校验 state ----
    callback_params = dict(urllib.parse.parse_qsl(authz["redirect_to"].split("?", 1)[1]))
    _step(3, "第三方平台(Client)", "收到回调，先校验 state 防伪，再取出 code")
    _http("➜ GitLab 回调到 Client", f"GET {gitlab.registered_redirect_uri}?"
          + urllib.parse.urlencode(callback_params))
    if callback_params.get("state") != client.state:
        _note("❌ state 不一致，可能是 CSRF 攻击，流程应立即中止！")
        return
    _note(f"✅ state 校验通过（{callback_params['state']}），确认这是我方发起的请求。")
    received_code = callback_params["code"]
    _pause(interactive)

    # ---- 第 4 步：Client 后台用 code+secret 换 token ----
    _step(4, "第三方平台(Client) 后台", "用 code + client_secret 换 access_token（服务器直连，不经浏览器）")
    token_request = {
        "grant_type": "authorization_code",
        "code": received_code,
        "client_id": client.client_id,
        "client_secret": client.client_secret,
        "redirect_uri": client.redirect_uri,
    }
    _http("➜ 请求", "POST http://<gitlab>/oauth/token\n"
          "Content-Type: application/x-www-form-urlencoded\n\n"
          + "\n".join(f"{k}={v}" for k, v in token_request.items()))
    token_resp = gitlab.oauth_token(token_request)
    _http("⬅ 响应", f"HTTP {token_resp['status']}\n"
          + "\n".join(f'"{k}": "{v}"' for k, v in token_resp.items() if k != "status"))
    if token_resp["status"] != 200:
        _note("换取 token 失败，流程中止。")
        return
    client.access_token = token_resp["access_token"]
    _note(
        "关键点：这一步在第三方平台的【后台服务器】完成，client_secret 从不出现在浏览器里。\n"
        "GitLab 校验 secret+code 都对，才发 access_token。这就是授权码模式比隐式模式安全的原因。"
    )
    _pause(interactive)

    # ---- 第 5 步：Client 用 token 调资源接口 ----
    _step(5, "第三方平台(Client)", "带着 access_token 调 GitLab API，拉取用户有权限的项目")
    _http("➜ 请求", "GET http://<gitlab>/api/v4/projects\n"
          f"Authorization: Bearer {client.access_token}")
    proj_resp = gitlab.api_projects(client.access_token)
    _http("⬅ 响应", f"HTTP {proj_resp['status']}\n{proj_resp.get('data')}")
    _note("GitLab 此刻扮演“资源服务器”：校验 token 有效 + scope 含 read_api，才返回数据。")
    _pause(interactive)

    # ---- 第 6 步：再拉某个项目的 commit ----
    if proj_resp["status"] == 200 and proj_resp["data"]:
        first_pid = proj_resp["data"][0]["id"]
        _step(6, "第三方平台(Client)", f"用同一个 token 拉取项目 {first_pid} 的 commit 记录")
        _http("➜ 请求", f"GET http://<gitlab>/api/v4/projects/{first_pid}/repository/commits\n"
              f"Authorization: Bearer {client.access_token}")
        commit_resp = gitlab.api_commits(client.access_token, first_pid)
        _http("⬅ 响应", f"HTTP {commit_resp['status']}\n{commit_resp.get('data')}")

    # ---- 结尾：演示无效 token 会被资源服务器拒绝 ----
    _step(7, "反面演示", "用一个伪造的 token 调 API，看 GitLab 如何拒绝")
    bad = gitlab.api_projects("ACCESS-伪造的令牌")
    _http("➜ 请求", "GET http://<gitlab>/api/v4/projects\nAuthorization: Bearer ACCESS-伪造的令牌")
    _http("⬅ 响应", f"HTTP {bad['status']}  {bad.get('error')}")
    _note("没有有效 token 就拿不到任何数据 —— 这正是 OAuth2 保护资源的方式。")

    print()
    print("=" * 72)
    print("  模拟结束。你已经看到 code→token→data 的完整链路。")
    print("  想连真实 GitLab？运行： python -m gitlab_oauth2_demo live")
    print("=" * 72)
