"""
live_flow.py —— 对接【真实 GitLab】走一遍 OAuth2 授权码流程（会联网）

它把 mock_flow 里模拟的每一步都换成真家伙：
  第 1 步：拼真实的 /oauth/authorize URL，打印出来让你在浏览器打开。
  第 2 步：你在真实 GitLab 页面登录并点“同意”。
  第 3 步：GitLab 重定向到本机启动的一个小回调服务器，我们捕获 code。
  第 4 步：用 urllib 向真实 /oauth/token 发 POST，用 code+secret 换 access_token。
  第 5/6 步：带 Bearer token 调 /api/v4/projects 和 commits，打印真实数据。

只用 Python 标准库（http.server + urllib），无需 pip 安装任何东西。

前提：你已在 GitLab 注册好 OAuth 应用，并通过环境变量提供 client_id/secret/redirect_uri。
      具体见 config.py 顶部说明。
"""

import http.server
import json
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

from . import config

# 用来在回调服务器线程和主线程之间传递捕获到的 query 参数
_callback_result: dict = {}
_callback_event = threading.Event()


class _CallbackHandler(http.server.BaseHTTPRequestHandler):
    """极简回调服务器：只处理 GitLab 重定向回来的那一个 GET 请求。"""

    def do_GET(self):  # noqa: N802 (stdlib 要求这个方法名)
        parsed = urllib.parse.urlparse(self.path)
        _, _, expected_path = config.redirect_host_port()
        if parsed.path != expected_path:
            self.send_response(404)
            self.end_headers()
            return

        # 解析出 code / state / error，存起来并通知主线程
        params = dict(urllib.parse.parse_qsl(parsed.query))
        _callback_result.update(params)
        _callback_event.set()

        # 给浏览器回一个友好的中文页面
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        if "error" in params:
            msg = f"授权失败：{params.get('error')}。可以关闭本页返回终端查看。"
        else:
            msg = "授权成功！已捕获到 code，请返回终端继续查看后续步骤。"
        self.wfile.write(f"<html><body style='font-family:sans-serif'><h2>{msg}</h2></body></html>"
                         .encode("utf-8"))

    def log_message(self, *args):
        """静默，不往终端打 http.server 默认日志，避免干扰教学输出。"""
        return


def _wait_for_callback(host: str, port: int) -> dict:
    """启动回调服务器，等 GitLab 把用户重定向回来（最多等 300 秒）。"""
    server = http.server.HTTPServer((host, port), _CallbackHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"  [本地回调服务器已启动] 正在 {host}:{port} 等待 GitLab 回调...")
    got = _callback_event.wait(timeout=300)
    server.shutdown()
    if not got:
        raise TimeoutError("等待授权回调超时（300 秒）。")
    return dict(_callback_result)


def _mask_token(token: str) -> str:
    """统一的 token 脱敏展示。"""
    if not token:
        return None
    if len(token) > 6:
        return token[:3] + "****" + token[-2:]
    return "****"


def _post_token(code: str) -> dict:
    """第 4 步：向真实 GitLab /oauth/token 换取 access_token。"""
    url = f"{config.BASE_URL}/oauth/token"
    data = urllib.parse.urlencode({
        "client_id": config.CLIENT_ID,
        "client_secret": config.CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": config.REDIRECT_URI,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_api(path: str, access_token: str):
    """带 Bearer token 调 GitLab API，返回解析后的 JSON。"""
    return _request_api(path, access_token, "GET")


def _request_api(path: str, access_token: str, method: str = "GET", data=None):
    """带 Bearer token 调 GitLab API，支持读请求和表单写请求。"""
    url = f"{config.BASE_URL}{path}"
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
    elif method == "POST":
        body = b""
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"Bearer {access_token}")
    if body is not None:
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body) if body else {}


def _get_api_all_pages(path: str, access_token: str) -> list:
    """分页拉取 GitLab 列表接口的全部结果。"""
    parsed = urllib.parse.urlsplit(path)
    params = [
        (k, v) for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
        if k not in ("page", "per_page")
    ]
    projects = []
    page = 1

    while True:
        page_params = params + [("per_page", "100"), ("page", str(page))]
        page_path = parsed.path + "?" + urllib.parse.urlencode(page_params)
        url = f"{config.BASE_URL}{page_path}"
        req = urllib.request.Request(url, method="GET")
        req.add_header("Authorization", f"Bearer {access_token}")
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            next_page = resp.headers.get("X-Next-Page", "").strip()

        if not isinstance(data, list):
            return data
        projects.extend(data)
        if not next_page:
            break
        page = int(next_page)

    return projects


def run() -> None:
    print()
    print("=" * 72)
    print("  OAuth2 授权码流程 · 对接【真实 GitLab】（会联网）")
    print("=" * 72)

    # 前置检查：凭证是否配好
    print("\n当前配置：")
    print(config.describe())
    if not config.is_ready():
        print()
        print("  ⚠️ 尚未配置 client_id / client_secret，无法连接真实 GitLab。")
        print("  请先在 GitLab 注册 OAuth 应用，然后按 config.py 顶部说明设置环境变量：")
        print("      export GITLAB_CLIENT_ID=...")
        print("      export GITLAB_CLIENT_SECRET=...")
        print("  配好后再运行： python -m gitlab_oauth2_demo live")
        print("  （现在可以先运行 simulate 模式，用假数据把流程看一遍。）")
        return

    host, port, _ = config.redirect_host_port()
    state = secrets.token_urlsafe(16)

    # ---- 第 1 步：拼授权 URL ----
    authorize_url = f"{config.BASE_URL}/oauth/authorize?" + urllib.parse.urlencode({
        "client_id": config.CLIENT_ID,
        "redirect_uri": config.REDIRECT_URI,
        "response_type": "code",
        "scope": config.SCOPE,
        "state": state,
    })
    print("\n【第 1 步】把你送去 GitLab 授权。请在浏览器打开下面这个地址：")
    print(f"\n  {authorize_url}\n")
    try:
        webbrowser.open(authorize_url)
        print("  （已尝试自动打开浏览器；若没弹出，请手动复制上面地址到浏览器。）")
    except Exception:
        print("  （无法自动打开浏览器，请手动复制上面地址到浏览器。）")

    # ---- 第 2/3 步：等回调，捕获 code ----
    print("\n【第 2-3 步】请在 GitLab 页面登录并点“同意授权”，之后浏览器会自动跳回本机。")
    result = _wait_for_callback(host, port)

    if "error" in result:
        print(f"\n  ❌ 授权被拒绝或失败：{result.get('error')}")
        return
    if result.get("state") != state:
        print("\n  ❌ state 校验失败，可能存在 CSRF 风险，已中止。")
        return
    code = result.get("code")
    print(f"\n  ✅ 已捕获授权码 code（前若干位）：{code[:10]}...  state 校验通过。")

    # ---- 第 4 步：换 token ----
    print("\n【第 4 步】后台用 code + client_secret 向 /oauth/token 换 access_token ...")
    try:
        token_resp = _post_token(code)
    except urllib.error.HTTPError as e:
        print(f"  ❌ 换取 token 失败：HTTP {e.code} {e.read().decode('utf-8', 'ignore')}")
        return
    except Exception as e:
        print(f"  ❌ 换取 token 出错：{e}")
        return
    access_token = token_resp.get("access_token")
    if not access_token:
        print(f"  ❌ 响应里没有 access_token：{token_resp}")
        return
    masked = access_token[:6] + "****" + access_token[-4:]
    print(f"  ✅ 拿到 access_token（脱敏）：{masked}")
    print(f"     token_type={token_resp.get('token_type')} expires_in={token_resp.get('expires_in')}秒")

    # ---- 第 5 步：调 API 取项目 ----
    print("\n【第 5 步】带 Bearer token 分页调 GET /api/v4/projects?membership=true ...")
    try:
        projects = _get_api_all_pages("/api/v4/projects?membership=true", access_token)
    except Exception as e:
        print(f"  ❌ 调用项目接口失败：{e}")
        return
    print(f"  ✅ 拿到全部 {len(projects)} 个项目：")
    for p in projects:
        print(f"     - [{p.get('id')}] {p.get('path_with_namespace')}")

    # ---- 第 6 步：取第一个项目的 commit ----
    if projects:
        pid = projects[0]["id"]
        print(f"\n【第 6 步】用同一个 token 取项目 {pid} 的最近 commit ...")
        try:
            commits = _get_api(f"/api/v4/projects/{pid}/repository/commits?per_page=5", access_token)
            for c in commits[:5]:
                print(f"     - {c.get('short_id')}  {c.get('title')}  ({c.get('author_name')})")
        except Exception as e:
            print(f"  （取 commit 失败，可能该项目无仓库或权限不足：{e}）")

    print()
    print("=" * 72)
    print("  真实流程走通！你已经用 OAuth2 令牌从 GitLab 拿到了自己的项目/commit 数据。")
    print("=" * 72)


# ---------------------------------------------------------------------------
# Web API 用：LiveSession 类封装单次授权流程状态
# ---------------------------------------------------------------------------

class LiveSession:
    """管理单次 OAuth2 授权流程的状态。

    状态机：init → waiting → success / error
    """

    def __init__(self):
        self.state = secrets.token_urlsafe(16)
        self.session_id = None   # 由 api_handlers 分配，用来在多用户列表里定位这一个用户
        self.status = "waiting"  # waiting | success | error
        self.error = None
        self.suggestion = None
        self.token_masked = None
        self.user = None
        self.projects = []
        self.repository_tree = []
        self.branches = []
        self.commits = []
        self.full_demo_resources = None
        self._access_token = None
        self._used_authorization_code = None
        # ---- 令牌生命周期相关（用来展示 OAuth2 与静态 token 的核心区别）----
        self._refresh_token = None       # 用来在不打扰用户的情况下换新 token
        self.refresh_token_masked = None
        self.token_type = None
        self.scope = None
        self.expires_in = None           # token 有效期（秒），静态 PAT 没有这个概念
        self.obtained_at = None          # 本次拿到 token 的时间戳
        self.refresh_count = 0           # 静默刷新了几次，体现“自动续期”
        self.revoked = False             # 是否已撤销，体现“可随时吊销”

    def get_authorize_url(self) -> str:
        """拼接 GitLab OAuth2 授权 URL。"""
        params = urllib.parse.urlencode({
            "client_id": config.CLIENT_ID,
            "redirect_uri": config.REDIRECT_URI,
            "response_type": "code",
            "scope": config.SCOPE,
            "state": self.state,
        })
        return f"{config.BASE_URL}/oauth/authorize?{params}"

    def handle_callback(self, code: str, received_state: str) -> dict:
        """处理 GitLab 回调：校验 state → 换 token → 调 API。"""
        # 校验 state
        if received_state != self.state:
            self.status = "error"
            self.error = "state 校验失败，可能存在 CSRF 风险"
            self.suggestion = "请重新发起授权流程"
            return self.get_result()

        if not code:
            self.status = "error"
            self.error = "GitLab 回调中没有 code"
            self.suggestion = "请重新发起授权流程"
            return self.get_result()

        if self._access_token and self._used_authorization_code == code:
            return self.get_result()

        # 用 code 换 token
        try:
            token_resp = self._exchange_token(code)
        except urllib.error.HTTPError as e:
            self.status = "error"
            body = e.read().decode("utf-8", "ignore")[:200]
            self.error = f"换取 token 失败：HTTP {e.code} - {body}"
            self.suggestion = f"请检查 client_id/client_secret 是否正确，GitLab 应用里的 Redirect URI 是否精确等于 {config.REDIRECT_URI}"
            return self.get_result()
        except Exception as e:
            self.status = "error"
            self.error = f"换取 token 网络错误：{e}"
            self.suggestion = "请检查 GitLab 地址是否可达，网络是否正常"
            return self.get_result()

        access_token = token_resp.get("access_token")
        if not access_token:
            self.status = "error"
            self.error = f"响应中无 access_token: {token_resp}"
            self.suggestion = "请检查 OAuth 应用配置是否正确"
            return self.get_result()

        self._access_token = access_token
        self._used_authorization_code = code
        self.revoked = False
        # 脱敏 token
        self.token_masked = _mask_token(access_token)
        # 记录令牌生命周期信息：这些正是 OAuth2 令牌区别于静态 PAT 的地方。
        self._refresh_token = token_resp.get("refresh_token")
        self.refresh_token_masked = _mask_token(self._refresh_token)
        self.token_type = token_resp.get("token_type")
        self.scope = token_resp.get("scope") or config.SCOPE
        self.expires_in = token_resp.get("expires_in")
        self.obtained_at = time.time()

        # 多做几个 API 调用，展示同一个 token 能访问不同资源。
        try:
            self.user = _get_api("/api/v4/user", access_token)
        except Exception:
            self.user = None

        try:
            self.projects = _get_api_all_pages("/api/v4/projects?membership=true", access_token)
        except Exception as e:
            self.status = "error"
            self.error = f"获取项目列表失败：{e}"
            self.suggestion = "token 有效但 API 调用失败，请检查 scope 是否包含 api 或 read_api"
            return self.get_result()

        # 取第一个项目的仓库目录和 commit，权限不足时不影响整体成功。
        if self.projects:
            pid = self.projects[0].get("id")
            try:
                self.repository_tree = _get_api(
                    f"/api/v4/projects/{pid}/repository/tree?per_page=8", access_token)
            except Exception:
                self.repository_tree = []
            try:
                self.branches = _get_api(
                    f"/api/v4/projects/{pid}/repository/branches?per_page=20", access_token)
            except Exception:
                self.branches = []
            try:
                self.commits = _get_api(
                    f"/api/v4/projects/{pid}/repository/commits?per_page=5", access_token)
            except Exception:
                self.commits = []

        self.status = "success"
        return self.get_result()

    def refresh_access_token(self) -> dict:
        """用 refresh_token 在后台换一张新的 access_token（不打扰用户重新登录）。

        这是 OAuth2 相对「静态 token / PAT」最直观的差异之一：
        令牌会过期，但客户端能凭 refresh_token 悄悄续期，用户全程无感。
        """
        if self.revoked:
            return {"ok": False, "error": "令牌已被撤销，无法刷新。请重新发起授权。"}
        if not self._refresh_token:
            return {
                "ok": False,
                "error": "本次授权没有返回 refresh_token，无法刷新。",
                "suggestion": "请确认 GitLab OAuth 应用勾选的 scope 允许刷新（通常授权码模式会返回 refresh_token）。",
            }

        old_masked = self.token_masked
        url = f"{config.BASE_URL}/oauth/token"
        data = urllib.parse.urlencode({
            "client_id": config.CLIENT_ID,
            "client_secret": config.CLIENT_SECRET,
            "refresh_token": self._refresh_token,
            "grant_type": "refresh_token",
            "redirect_uri": config.REDIRECT_URI,
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                token_resp = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:200]
            return {
                "ok": False,
                "error": f"刷新失败：HTTP {e.code} - {body}",
                "suggestion": "refresh_token 可能已过期或被吊销，请重新发起授权。",
            }
        except Exception as e:
            return {"ok": False, "error": f"刷新出错：{e}"}

        new_token = token_resp.get("access_token")
        if not new_token:
            return {"ok": False, "error": f"刷新响应中没有 access_token：{token_resp}"}

        # 用新令牌替换旧令牌；GitLab 通常会同时轮换 refresh_token。
        self._access_token = new_token
        self.token_masked = _mask_token(new_token)
        if token_resp.get("refresh_token"):
            self._refresh_token = token_resp.get("refresh_token")
            self.refresh_token_masked = _mask_token(self._refresh_token)
        self.token_type = token_resp.get("token_type") or self.token_type
        self.scope = token_resp.get("scope") or self.scope
        self.expires_in = token_resp.get("expires_in") or self.expires_in
        self.obtained_at = time.time()
        self.refresh_count += 1

        return {
            "ok": True,
            "old_token_masked": old_masked,
            "new_token_masked": self.token_masked,
            "refresh_token_masked": self.refresh_token_masked,
            "expires_in": self.expires_in,
            "refresh_count": self.refresh_count,
            "message": (
                f"已用 refresh_token 换到一张新的 access_token（{old_masked} → {self.token_masked}），"
                "全程没有让用户重新登录。这正是 OAuth2 令牌能自动续期、而静态 token 做不到的地方。"
            ),
        }

    def revoke_access_token(self) -> dict:
        """调 /oauth/revoke 撤销当前 access_token，并立刻验证它已失效。

        体现 OAuth2 令牌「可随时精确吊销」的特性：一旦撤销，
        同一个 token 再去调 API 就会被资源服务器拒绝（401）。
        """
        if self.revoked:
            return {"ok": False, "error": "令牌已经撤销过了。"}
        if not self._access_token:
            return {"ok": False, "error": "尚未完成授权，没有可撤销的令牌。"}

        revoked_masked = self.token_masked
        url = f"{config.BASE_URL}/oauth/revoke"
        data = urllib.parse.urlencode({
            "client_id": config.CLIENT_ID,
            "client_secret": config.CLIENT_SECRET,
            "token": self._access_token,
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                resp.read()
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:200]
            return {
                "ok": False,
                "error": f"撤销失败：HTTP {e.code} - {body}",
                "suggestion": "请确认 GitLab 版本支持 /oauth/revoke，且 client_id/secret 正确。",
            }
        except Exception as e:
            return {"ok": False, "error": f"撤销出错：{e}"}

        # 立刻用被撤销的 token 再调一次 API，验证它确实失效了。
        verify_status = None
        verify_detail = ""
        try:
            _get_api("/api/v4/user", self._access_token)
            verify_detail = "⚠️ 意外：撤销后调用仍然成功（部分 GitLab 版本 token 失效有短暂延迟，可稍后再试）。"
        except urllib.error.HTTPError as e:
            verify_status = e.code
            if e.code in (401, 403):
                verify_detail = f"✅ 已验证：撤销后用同一个 token 调 /api/v4/user 返回 HTTP {e.code}，令牌确实失效了。"
            else:
                verify_detail = f"撤销后调用返回 HTTP {e.code}。"
        except Exception as e:
            verify_detail = f"撤销后验证调用出错：{e}"

        # 只标记 revoked，不改 status：保持 status=success 让结果面板仍可渲染，
        # 由 revoked/can_revoke/can_refresh 等字段驱动界面进入“已撤销”状态。
        self.revoked = True

        return {
            "ok": True,
            "revoked_token_masked": revoked_masked,
            "verify_status": verify_status,
            "message": (
                f"已撤销 access_token（{revoked_masked}）。{verify_detail} "
                "静态 token 想止损只能去后台手动删，而 OAuth2 令牌可由客户端或用户随时精确吊销。"
            ),
        }

    def run_star_demo(self, project_id=None) -> dict:
        """执行一次可回滚写操作：星标项目后立即取消星标。"""
        if not self._access_token:
            return {"ok": False, "error": "尚未完成授权，无法执行写操作"}
        if not self.projects:
            return {"ok": False, "error": "没有可操作的项目"}

        pid = project_id or self.projects[0].get("id")
        project_name = ""
        for project in self.projects:
            if str(project.get("id")) == str(pid):
                project_name = project.get("path_with_namespace") or project.get("name") or ""
                break

        try:
            _request_api(f"/api/v4/projects/{pid}/star", self._access_token, "POST")
            _request_api(f"/api/v4/projects/{pid}/unstar", self._access_token, "DELETE")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:200]
            return {
                "ok": False,
                "error": f"写操作失败：HTTP {e.code} - {body}",
                "suggestion": "请确认 GitLab OAuth 应用和本次授权 scope 包含 api。",
            }
        except Exception as e:
            return {"ok": False, "error": f"写操作失败：{e}"}

        return {
            "ok": True,
            "project_id": pid,
            "project_name": project_name,
            "message": "已完成：星标项目 → 立即取消星标。这个操作证明 token 具备写 API 的能力，且没有留下星标状态。",
        }

    def run_branch_demo(self, project_id=None) -> dict:
        """执行一次可回滚分支操作：创建临时分支后立即删除。"""
        if not self._access_token:
            return {"ok": False, "error": "尚未完成授权，无法执行分支操作"}
        if not self.projects:
            return {"ok": False, "error": "没有可操作的项目"}

        project = self.projects[0]
        pid = project_id or project.get("id")
        for item in self.projects:
            if str(item.get("id")) == str(pid):
                project = item
                break

        ref = project.get("default_branch") or "main"
        branch_name = "oauth2-demo-temp-branch"
        query = urllib.parse.urlencode({"branch": branch_name, "ref": ref})
        encoded_branch = urllib.parse.quote(branch_name, safe="")

        try:
            _request_api(f"/api/v4/projects/{pid}/repository/branches?{query}", self._access_token, "POST")
            _request_api(f"/api/v4/projects/{pid}/repository/branches/{encoded_branch}", self._access_token, "DELETE")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:200]
            return {
                "ok": False,
                "error": f"分支操作失败：HTTP {e.code} - {body}",
                "suggestion": "请确认 GitLab OAuth 应用和本次授权 scope 包含 api、write_repository，且你对该项目有创建分支权限。",
            }
        except Exception as e:
            return {"ok": False, "error": f"分支操作失败：{e}"}

        return {
            "ok": True,
            "project_id": pid,
            "project_name": project.get("path_with_namespace") or project.get("name") or "",
            "branch_name": branch_name,
            "ref": ref,
            "message": f"已完成：从 {ref} 创建临时分支 {branch_name} → 立即删除。这个操作证明 token 可以操作仓库分支，且没有留下临时分支。",
        }

    def run_full_demo(self) -> dict:
        """创建一组临时资源，保留到用户点击删除按钮再清理。"""
        if not self._access_token:
            return {"ok": False, "error": "尚未完成授权，无法执行综合演示"}
        if self.full_demo_resources:
            return {
                "ok": False,
                "operations": [],
                "cleanup": [],
                "cleanup_available": True,
                "resources": self.full_demo_resources,
                "summary": "上一组临时资源还没有删除，请先点击“立即删除临时资源”。",
                "suggestion": "为了让你明确参与创建和删除流程，每次只保留一组待删除的临时资源。",
            }

        suffix = self._new_demo_suffix()
        group_name = f"oauth2-demo-g-{suffix}"
        project_name = f"oauth2-demo-p-{suffix}"
        branch_name = f"oauth2-demo-b-{suffix}"
        tag_name = f"oauth2-demo-t-{suffix}"
        file_path = f"oauth2-demo-{suffix}.md"
        encoded_file_path = urllib.parse.quote(file_path, safe="")
        operations = []
        resources = {"group": None, "project": None}
        group = None
        project = None
        issue = None
        default_branch = "main"

        def describe_error(error: Exception) -> str:
            if isinstance(error, urllib.error.HTTPError):
                body = error.read().decode("utf-8", "ignore")[:300]
                return f"HTTP {error.code} - {body}"
            return str(error)

        def ok(step: str, detail: str, payload=None):
            operations.append({"step": step, "status": "ok", "detail": detail, "payload": payload or {}})

        def fail(step: str, error: Exception):
            operations.append({"step": step, "status": "failed", "detail": describe_error(error)})

        try:
            group = self._create_demo_group(group_name)
            resources["group"] = {"id": group.get("id"), "name": group.get("full_path") or group_name}
            ok("创建临时群组", resources["group"]["name"], {"id": group.get("id")})

            project = self._create_demo_project(project_name, group.get("id"))
            resources["project"] = {
                "id": project.get("id"),
                "name": project.get("path_with_namespace") or project_name,
            }
            default_branch = project.get("default_branch") or "main"
            ok("创建临时项目", resources["project"]["name"], {"id": project.get("id")})

            branch = _request_api(
                f"/api/v4/projects/{project.get('id')}/repository/branches",
                self._access_token,
                "POST",
                {"branch": branch_name, "ref": default_branch},
            )
            ok("创建临时分支", branch.get("name") or branch_name, {"ref": default_branch})

            file_create = _request_api(
                f"/api/v4/projects/{project.get('id')}/repository/files/{encoded_file_path}",
                self._access_token,
                "POST",
                {
                    "branch": branch_name,
                    "content": "# OAuth2 demo\n\ncreated by GitLab OAuth2 access token\n",
                    "commit_message": "oauth2 demo create temp file",
                },
            )
            ok("创建仓库文件", file_path, {"file_path": file_create.get("file_path") or file_path})

            _request_api(
                f"/api/v4/projects/{project.get('id')}/repository/files/{encoded_file_path}",
                self._access_token,
                "PUT",
                {
                    "branch": branch_name,
                    "content": "# OAuth2 demo\n\ncreated and updated by GitLab OAuth2 access token\n",
                    "commit_message": "oauth2 demo update temp file",
                },
            )
            ok("更新仓库文件", file_path)

            issue = _request_api(f"/api/v4/projects/{project.get('id')}/issues", self._access_token, "POST", {
                "title": f"OAuth2 demo issue {suffix}",
                "description": "这个 Issue 由 OAuth2 access_token 通过 GitLab API 创建。",
            })
            ok("创建 Issue", f"#{issue.get('iid')} {issue.get('title')}", {"iid": issue.get("iid")})

            note = _request_api(
                f"/api/v4/projects/{project.get('id')}/issues/{issue.get('iid')}/notes",
                self._access_token,
                "POST",
                {"body": "OAuth2 demo comment: token 可以写入 Issue 评论。"},
            )
            ok("添加 Issue 评论", note.get("body") or "已添加评论", {"id": note.get("id")})

            _request_api(
                f"/api/v4/projects/{project.get('id')}/issues/{issue.get('iid')}",
                self._access_token,
                "PUT",
                {"state_event": "close"},
            )
            ok("关闭 Issue", f"#{issue.get('iid')} 已关闭")

            tag = _request_api(f"/api/v4/projects/{project.get('id')}/repository/tags", self._access_token, "POST", {
                "tag_name": tag_name,
                "ref": branch_name,
                "message": "OAuth2 demo temporary tag",
            })
            ok("创建 Tag", tag.get("name") or tag_name)

            merge_request = _request_api(
                f"/api/v4/projects/{project.get('id')}/merge_requests",
                self._access_token,
                "POST",
                {
                    "source_branch": branch_name,
                    "target_branch": default_branch,
                    "title": f"OAuth2 demo MR {suffix}",
                    "remove_source_branch": "false",
                },
            )
            ok("创建 Merge Request", f"!{merge_request.get('iid')} {merge_request.get('title')}", {"iid": merge_request.get("iid")})

            _request_api(
                f"/api/v4/projects/{project.get('id')}/merge_requests/{merge_request.get('iid')}",
                self._access_token,
                "PUT",
                {"state_event": "close"},
            )
            ok("关闭 Merge Request", f"!{merge_request.get('iid')} 已关闭")
        except Exception as e:
            fail("创建流程中断", e)

        self.full_demo_resources = resources if resources.get("group") or resources.get("project") else None
        failed = [item for item in operations if item.get("status") == "failed"]
        return {
            "ok": not failed,
            "operations": operations,
            "cleanup": [],
            "cleanup_available": bool(self.full_demo_resources),
            "resources": self.full_demo_resources or {},
            "summary": "创建流程已执行，临时资源已保留。现在你可以点击“立即删除临时资源”亲自触发删除。",
            "suggestion": None if not failed else "如果创建中断，页面仍会提供删除按钮清理已经创建成功的临时资源。",
        }

    def _new_demo_suffix(self) -> str:
        """生成足够随机的临时资源后缀，降低 GitLab 磁盘仓库路径冲突概率。"""
        return f"{int(time.time() * 1000)}-{secrets.token_hex(8)}"

    def _create_demo_group(self, group_name: str) -> dict:
        last_error = None
        for attempt in range(3):
            name = group_name if attempt == 0 else f"{group_name}-{secrets.token_hex(4)}"
            try:
                return _request_api("/api/v4/groups", self._access_token, "POST", {
                    "name": name,
                    "path": name,
                    "visibility": "private",
                })
            except urllib.error.HTTPError as e:
                last_error = f"HTTP {e.code} - {e.read().decode('utf-8', 'ignore')[:300]}"
        raise RuntimeError(f"创建临时群组失败，已重试 3 次：{last_error}")

    def _create_demo_project(self, project_name: str, namespace_id) -> dict:
        last_error = None
        for attempt in range(3):
            name = project_name if attempt == 0 else f"{project_name}-{secrets.token_hex(4)}"
            try:
                return _request_api("/api/v4/projects", self._access_token, "POST", {
                    "name": name,
                    "path": name,
                    "namespace_id": namespace_id,
                    "visibility": "private",
                    "initialize_with_readme": "true",
                })
            except urllib.error.HTTPError as e:
                last_error = f"HTTP {e.code} - {e.read().decode('utf-8', 'ignore')[:300]}"
        raise RuntimeError(f"创建临时项目失败，已重试 3 次：{last_error}")

    def delete_full_demo_resources(self) -> dict:
        """删除上一次综合演示创建的临时项目和群组。"""
        if not self._access_token:
            return {"ok": False, "error": "尚未完成授权，无法删除临时资源"}
        if not self.full_demo_resources:
            return {
                "ok": False,
                "operations": [],
                "cleanup": [],
                "cleanup_available": False,
                "resources": {},
                "summary": "当前没有待删除的综合演示临时资源。",
            }

        cleanup = []
        resources = dict(self.full_demo_resources)

        def describe_error(error: Exception) -> str:
            if isinstance(error, urllib.error.HTTPError):
                body = error.read().decode("utf-8", "ignore")[:300]
                return f"HTTP {error.code} - {body}"
            return str(error)

        def cleanup_ok(step: str, detail: str):
            cleanup.append({"step": step, "status": "ok", "detail": detail})

        def cleanup_fail(step: str, error: Exception):
            cleanup.append({"step": step, "status": "failed", "detail": describe_error(error)})

        project = resources.get("project")
        if project and project.get("id"):
            try:
                _request_api(f"/api/v4/projects/{project.get('id')}", self._access_token, "DELETE")
                cleanup_ok("删除临时项目", project.get("name") or str(project.get("id")))
                resources["project"] = None
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    cleanup_ok("删除临时项目", f"{project.get('name') or project.get('id')} 已不存在")
                    resources["project"] = None
                else:
                    cleanup_fail("删除临时项目", e)
            except Exception as e:
                cleanup_fail("删除临时项目", e)

        group = resources.get("group")
        if group and group.get("id"):
            try:
                _request_api(f"/api/v4/groups/{group.get('id')}", self._access_token, "DELETE")
                cleanup_ok("删除临时群组", group.get("name") or str(group.get("id")))
                resources["group"] = None
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    cleanup_ok("删除临时群组", f"{group.get('name') or group.get('id')} 已不存在")
                    resources["group"] = None
                else:
                    cleanup_fail("删除临时群组", e)
            except Exception as e:
                cleanup_fail("删除临时群组", e)

        self.full_demo_resources = resources if resources.get("group") or resources.get("project") else None
        failed = [item for item in cleanup if item.get("status") == "failed"]
        return {
            "ok": not failed,
            "operations": [],
            "cleanup": cleanup,
            "cleanup_available": bool(self.full_demo_resources),
            "resources": self.full_demo_resources or {},
            "summary": "删除流程已执行。" if not failed else "删除流程已执行，但仍有资源需要再次处理。",
            "suggestion": None if not failed else "如果 GitLab 正在异步删除项目，稍等几秒后可以再次点击删除按钮。",
        }

    def get_result(self) -> dict:
        """返回当前状态数据。"""
        result = {"status": self.status, "session_id": self.session_id}
        if self.status == "success":
            result["token_masked"] = self.token_masked
            # 令牌生命周期信息：这些字段是 OAuth2 令牌独有、静态 PAT 没有的。
            result["refresh_token_masked"] = self.refresh_token_masked
            result["token_type"] = self.token_type
            result["scope"] = self.scope
            result["expires_in"] = self.expires_in
            result["obtained_at"] = self.obtained_at
            result["refresh_count"] = self.refresh_count
            result["can_refresh"] = bool(self._refresh_token) and not self.revoked
            result["can_revoke"] = bool(self._access_token) and not self.revoked
            result["revoked"] = self.revoked
            result["user"] = self.user
            result["project_count"] = len(self.projects) if self.projects else 0
            result["projects"] = self.projects if self.projects else []
            result["repository_tree"] = self.repository_tree[:8] if self.repository_tree else []
            result["branches"] = self.branches[:20] if self.branches else []
            result["commits"] = self.commits[:5] if self.commits else []
            result["write_demo_available"] = bool(self.projects)
            result["branch_demo_available"] = bool(self.projects)
            result["full_demo_available"] = True
        elif self.status == "error":
            result["error"] = self.error
            result["suggestion"] = self.suggestion
        return result

    def get_card(self) -> dict:
        """返回用于「多用户列表」的精简卡片数据（不含大列表，减小体积）。

        多用户视角的核心：同一个应用(client_id) 下，每个授权用户是一张独立卡片，
        各自持有互不相同的令牌、只能看到各自有权限的数据、可被单独刷新/撤销。
        """
        card = {
            "session_id": self.session_id,
            "status": self.status,
            "revoked": self.revoked,
        }
        if self.status == "success":
            username = None
            name = None
            if self.user:
                username = self.user.get("username")
                name = self.user.get("name")
            card.update({
                "username": username,
                "name": name,
                "token_masked": self.token_masked,
                "refresh_token_masked": self.refresh_token_masked,
                "scope": self.scope,
                "expires_in": self.expires_in,
                "obtained_at": self.obtained_at,
                "refresh_count": self.refresh_count,
                "project_count": len(self.projects) if self.projects else 0,
                "can_refresh": bool(self._refresh_token) and not self.revoked,
                "can_revoke": bool(self._access_token) and not self.revoked,
            })
        elif self.status == "error":
            card["error"] = self.error
        return card

    def _exchange_token(self, code: str) -> dict:
        """向 GitLab /oauth/token 换取 access_token。"""
        url = f"{config.BASE_URL}/oauth/token"
        data = urllib.parse.urlencode({
            "client_id": config.CLIENT_ID,
            "client_secret": config.CLIENT_SECRET,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": config.REDIRECT_URI,
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
