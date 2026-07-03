"""
config.py —— live 模式的配置

live 模式需要连接真实 GitLab，所以要提供你在 GitLab 里注册 OAuth 应用后拿到的凭证。
为了不把敏感信息写死在代码里，这里【优先读环境变量】，读不到再用下面的默认值。

在终端里这样设置（推荐，避免把 secret 写进文件）：
    export GITLAB_BASE_URL="http://gitlab-backup02.xiaopeng.local:18080"
    export GITLAB_CLIENT_ID="你在GitLab注册应用后拿到的Application ID"
    export GITLAB_CLIENT_SECRET="对应的Secret"
    # 回调地址必须和你在 GitLab 注册应用时填的完全一致，默认用下面这个本地地址即可
    export GITLAB_REDIRECT_URI="http://localhost:8765/callback"
    export GITLAB_SCOPE="read_api"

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
REDIRECT_URI = os.environ.get("GITLAB_REDIRECT_URI", "http://localhost:8765/callback")

# 申请的权限范围。read_api 足够列项目、读 commit。
SCOPE = os.environ.get("GITLAB_SCOPE", "read_api")


def redirect_host_port():
    """从 REDIRECT_URI 解析出本地回调服务器要监听的 host 和 port。"""
    import urllib.parse

    parsed = urllib.parse.urlparse(REDIRECT_URI)
    host = parsed.hostname or "localhost"
    port = parsed.port or 8765
    path = parsed.path or "/callback"
    return host, port, path


def is_ready() -> bool:
    """判断 live 模式必需的凭证是否都配好了。"""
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
