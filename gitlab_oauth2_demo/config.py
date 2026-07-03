"""
config.py —— 真实授权页的配置

真实授权页需要连接真实 GitLab，所以要提供你在 GitLab 里注册 OAuth 应用后拿到的凭证。
为了不把敏感信息写死在代码里，这里【优先读环境变量】，读不到再用下面的默认值。

在终端里这样设置（推荐，避免把 secret 写进文件）：
    export GITLAB_BASE_URL="http://gitlab-backup02.xiaopeng.local:18080"
    export GITLAB_CLIENT_ID="你在GitLab注册应用后拿到的Application ID"
    export GITLAB_CLIENT_SECRET="对应的Secret"
    # 回调地址必须和你在 GitLab 注册应用时填的完全一致，默认用下面这个本地地址即可
    export GITLAB_REDIRECT_URI="http://localhost:5173/callback"
    export GITLAB_SCOPE="api read_user read_repository write_repository read_registry write_registry"

安全提醒：client_secret 属于敏感信息，不要提交到 git 仓库，建议用环境变量传入。
"""

import os

# GitLab 根地址（末尾不要带斜杠）。默认用需求文档里给出的内网地址。
BASE_URL = os.environ.get(
    "GITLAB_BASE_URL", "http://gitlab-backup02.xiaopeng.local:18080"
).rstrip("/")

# 在 GitLab 注册 OAuth 应用后得到的凭证
CLIENT_ID = os.environ.get("GITLAB_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("GITLAB_CLIENT_SECRET", "")

# 本地回调服务器地址。必须和 GitLab 注册应用时填写的 Redirect URI 完全一致。
REDIRECT_URI = os.environ.get("GITLAB_REDIRECT_URI", "http://localhost:5173/callback")

# 申请的权限范围。api 用于演示读写 API，read_user/read_repository 用于展示更多资源。
SCOPE = os.environ.get("GITLAB_SCOPE", "api read_user read_repository write_repository read_registry write_registry")


def redirect_host_port():
    """从 REDIRECT_URI 解析出本地回调服务器要监听的 host 和 port。"""
    import urllib.parse

    parsed = urllib.parse.urlparse(REDIRECT_URI)
    host = parsed.hostname or "localhost"
    port = parsed.port or 5173
    path = parsed.path or "/callback"
    return host, port, path


def is_ready() -> bool:
    """判断真实授权必需的凭证是否都配好了。"""
    return bool(CLIENT_ID and CLIENT_SECRET)


def describe() -> str:
    """返回当前配置的可读摘要（secret 做脱敏，绝不明文回显）。"""
    masked_secret = (
        (CLIENT_SECRET[:3] + "****" + CLIENT_SECRET[-2:])
        if len(CLIENT_SECRET) > 6
        else ("****" if CLIENT_SECRET else "(未设置)")
    )
    return (
        f"  GITLAB_BASE_URL     = {BASE_URL}\n"
        f"  GITLAB_CLIENT_ID    = {CLIENT_ID or '(未设置)'}\n"
        f"  GITLAB_CLIENT_SECRET= {masked_secret}\n"
        f"  GITLAB_REDIRECT_URI = {REDIRECT_URI}\n"
        f"  GITLAB_SCOPE        = {SCOPE}"
    )


# ---------------------------------------------------------------------------
# Web API 用：运行时配置更新（供 api_handlers.py 调用）
# ---------------------------------------------------------------------------

def is_configured() -> bool:
    """判断必要凭证是否已配置（Web API 用，等价于 is_ready）。"""
    return bool(CLIENT_ID and CLIENT_SECRET)


def update_from_dict(d: dict) -> None:
    """接收前端表单数据更新运行时配置。

    注意：这只修改模块级全局变量，不会写入环境变量或文件。
    进程重启后配置回到环境变量的值。
    """
    global BASE_URL, CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, SCOPE
    if d.get("base_url"):
        BASE_URL = d["base_url"].rstrip("/")
    if d.get("client_id"):
        CLIENT_ID = d["client_id"]
    if d.get("client_secret"):
        CLIENT_SECRET = d["client_secret"]
    if d.get("redirect_uri"):
        REDIRECT_URI = d["redirect_uri"]
    if d.get("scope"):
        SCOPE = d["scope"]


def get_summary() -> str:
    """返回脱敏配置摘要（Web API 用）。"""
    return describe()


def reset() -> None:
    """重置配置为环境变量值（用于前端"重新配置"功能）。"""
    global BASE_URL, CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, SCOPE
    BASE_URL = os.environ.get(
        "GITLAB_BASE_URL", "http://gitlab-backup02.xiaopeng.local:18080"
    ).rstrip("/")
    CLIENT_ID = os.environ.get("GITLAB_CLIENT_ID", "")
    CLIENT_SECRET = os.environ.get("GITLAB_CLIENT_SECRET", "")
    REDIRECT_URI = os.environ.get("GITLAB_REDIRECT_URI", "http://localhost:5173/callback")
    SCOPE = os.environ.get("GITLAB_SCOPE", "api read_user read_repository write_repository read_registry write_registry")
