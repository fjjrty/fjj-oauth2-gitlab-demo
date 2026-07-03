"""
concepts.py —— OAuth2 概念讲解（离线，不联网）

这个模块不发任何网络请求，它只是把 OAuth2 的核心概念用「大白话 + GitLab 场景」
讲清楚，输出到终端。你可以把它当成一份「会说话的讲义」。

阅读顺序对应函数：
    explain_problem()        OAuth2 到底解决什么问题
    explain_roles()          OAuth2 的四个角色，以及 GitLab 场景里谁是谁
    explain_authorization_code_flow()  授权码流程的每一步
    explain_gitlab_side()    GitLab 侧需要提供/配置什么
    explain_scopes()         scope（权限范围）是怎么回事
"""

# ---------------------------------------------------------------------------
# 一些让终端输出更好看的小工具（纯打印，无副作用）
# ---------------------------------------------------------------------------

BAR = "=" * 72
THIN = "-" * 72


def _title(text: str) -> None:
    """打印一个醒目的章节标题。"""
    print()
    print(BAR)
    print(f"  {text}")
    print(BAR)


def _para(text: str) -> None:
    """打印一段正文（自动带缩进，便于阅读）。"""
    for line in text.strip("\n").split("\n"):
        print(f"  {line}")
    print()


# ---------------------------------------------------------------------------
# 讲解内容
# ---------------------------------------------------------------------------

def explain_problem() -> None:
    _title("1. OAuth2 到底解决什么问题？")
    _para(
        """
一句话：OAuth2 让「第三方平台」能在【用户授权】的前提下，代表用户去访问
用户在【另一个系统】里的数据，而【全程不需要拿到用户的账号密码】。

放到你的需求里：
  • 「另一个系统」            = 公司内部 GitLab
  • 「第三方平台」            = 提出需求、想拿数据的那个平台
  • 「用户的数据」            = 该用户有权限访问的项目、仓库、commit 记录

如果没有 OAuth2，第三方平台想拿数据只有两条糟糕的老路：
  ✗ 方案A：让用户把 GitLab 账号密码告诉第三方平台。
           —— 极度危险：密码泄露 = 整个 GitLab 账号被接管，且无法只给部分权限、无法随时撤销。
  ✗ 方案B：让用户手动把 Personal Access Token 复制粘贴给第三方平台。
           —— 权限粗糙、容易泄露、撤销麻烦，用户体验差。

OAuth2 用「授权，而不是共享密码」的思路解决了这个问题：
  ✓ 用户只在 GitLab 自己的登录页输入密码（第三方平台永远看不到密码）。
  ✓ 用户可以只授予「读取项目」这类有限权限（scope）。
  ✓ 第三方平台最终拿到的是一个有时效、可撤销、权限受限的「令牌 access_token」，
    而不是密码。令牌泄露的影响远小于密码，且能随时吊销。
"""
    )


def explain_roles() -> None:
    _title("2. OAuth2 的四个角色（以及 GitLab 场景里谁是谁）")
    _para(
        """
OAuth2 规范里定义了四个角色。先记住抽象名字，再对应到你的场景：

  ┌────────────────────────┬──────────────────────────┬────────────────────────────┐
  │ OAuth2 术语            │ 通俗理解                 │ 你的 GitLab 场景里是谁      │
  ├────────────────────────┼──────────────────────────┼────────────────────────────┤
  │ Resource Owner         │ 资源的主人 = 用户本人    │ 登录 GitLab 的那个开发者    │
  │ Client                 │ 想访问资源的第三方应用   │ 提出需求的第三方平台        │
  │ Authorization Server   │ 负责「登录+发令牌」的一方│ GitLab（它的 /oauth/* 接口）│
  │ Resource Server        │ 真正存放数据、按令牌放行 │ GitLab（它的 /api/v4/* 接口）│
  └────────────────────────┴──────────────────────────┴────────────────────────────┘

关键认知（很多人第一次学会卡在这）：
  ★ 在 GitLab 场景里，「授权服务器」和「资源服务器」是【同一个 GitLab】，
    只是它对外提供了两组不同用途的接口：
        - 授权服务器职责：/oauth/authorize（让用户登录并同意授权）
                          /oauth/token    （用授权码换 access_token）
        - 资源服务器职责：/api/v4/projects、/api/v4/.../commits 等（拿令牌来换数据）

  ★ 第三方平台（Client）在这里既不是 GitLab，也不是用户，它是「中间的申请方」。
    它需要先在 GitLab 里「注册」自己，拿到一对身份凭证：client_id + client_secret。
"""
    )


def explain_authorization_code_flow() -> None:
    _title("3. 授权码流程（Authorization Code Flow）—— GitLab 用的就是它")
    _para(
        """
OAuth2 有好几种「流程（grant type）」，服务端到服务端、有后端的 Web 应用最常用、也最安全的是
「授权码模式 Authorization Code」。GitLab 接第三方平台，用的就是它。

下面是完整的 6 步。把 U=用户、C=第三方平台、G=GitLab 记在心里：
"""
    )
    _para(
        """
【第 0 步｜前置一次性准备】
   第三方平台管理员先在 GitLab 里注册一个 OAuth 应用，填好回调地址 redirect_uri，
   GitLab 发给它：client_id（公开）+ client_secret（保密）。这步只做一次。

【第 1 步｜C 把用户「送」去 GitLab 登录】
   用户在第三方平台点「用 GitLab 登录/授权」，第三方平台把浏览器重定向到：
       GET http://<gitlab>/oauth/authorize
           ?client_id=<应用ID>
           &redirect_uri=<回调地址>
           &response_type=code          <- 固定值，表示「我要走授权码模式」
           &scope=read_api               <- 我申请的权限范围
           &state=<随机字符串>           <- 防 CSRF，稍后原样校验

【第 2 步｜U 在 GitLab 上登录并点「同意授权」】
   注意：用户是在 GitLab 自己的页面输密码，第三方平台全程看不到密码。
   用户看到「某平台想读取你的 API 数据，是否同意？」→ 点同意。

【第 3 步｜G 把用户「送回」第三方平台，并夹带一张 code】
   GitLab 重定向回第三方平台的 redirect_uri：
       GET <回调地址>?code=<授权码>&state=<原样返回的随机串>
   这个 code 是一次性的、很快过期的「临时凭证」，本身还不能拿数据。

【第 4 步｜C 在后台用 code + secret 换 access_token】（关键的一步，走后端、不经浏览器）
       POST http://<gitlab>/oauth/token
       body: client_id, client_secret, code,
             grant_type=authorization_code, redirect_uri
   GitLab 校验通过后返回：
       { "access_token": "....", "token_type": "bearer", "expires_in": 7200,
         "refresh_token": "...." }
   为什么要用 code 再换一次？因为 code 走的是浏览器（可能被看到），
   而 client_secret 只在服务器后台出现，两者都对上才发令牌 —— 更安全。

【第 5 步｜C 拿 access_token 去调 GitLab API 取数据】
       GET http://<gitlab>/api/v4/projects
           Header: Authorization: Bearer <access_token>
   GitLab（此刻扮演资源服务器）校验令牌 + 令牌的 scope，放行并返回项目列表。
   拿 commit 同理：GET /api/v4/projects/<id>/repository/commits

一句话串起来：
   C 把 U 送去 G 登录 → G 发 code 回 C → C 用 code 私下换 token → C 拿 token 取数据。
"""
    )
    _print_ascii_diagram()


def _print_ascii_diagram() -> None:
    _para(
        """
时序图（← → 表示 HTTP 请求方向）：

   用户U              第三方平台C                 GitLab G
    │                     │                          │
    │  1.点“用GitLab登录” │                          │
    │────────────────────>│                          │
    │                     │ 2.302重定向到 /oauth/authorize
    │<─────────────────────────────────────────────> │  (浏览器打开GitLab登录页)
    │  3.输入密码+点同意（只发生在GitLab页面）        │
    │────────────────────────────────────────────────>│
    │                     │ 4.302重定向回 redirect_uri?code=xxx
    │<────────────────────│<─────────────────────────│
    │                     │ 5.POST /oauth/token (code+secret) —后台直连，无浏览器
    │                     │─────────────────────────>│
    │                     │ 6.返回 access_token       │
    │                     │<─────────────────────────│
    │                     │ 7.GET /api/v4/projects (Bearer token)
    │                     │─────────────────────────>│
    │                     │ 8.返回项目/commit数据     │
    │                     │<─────────────────────────│
"""
    )


def explain_gitlab_side() -> None:
    _title("4. GitLab 侧需要提供/配置什么？（回答你需求里的核心疑问）")
    _para(
        """
你的需求问：三方平台接入 GitLab OAuth2 时，GitLab 侧要提供哪些能力或配置？答案：

A. GitLab 天生就是一个 OAuth2 授权服务器 + 资源服务器，无需额外装插件。
   它内置了这些标准端点：
       /oauth/authorize   授权端点（用户登录并同意）
       /oauth/token       令牌端点（换 access_token / 刷新 token）
       /oauth/revoke      吊销令牌
       /api/v4/*          资源端点（受令牌保护的数据接口）

B. 需要「注册一个 OAuth 应用」，产出 client_id / client_secret / redirect_uri。
   注册位置有三种范围，按需选：
       - 用户级：  用户设置 → Applications（个人自用）
       - 群组级：  群组 → Settings → Applications
       - 实例级：  管理员 Admin Area → Applications（面向全公司的第三方平台，通常用这个）
   注册时必须填：
       - Name           应用名字
       - Redirect URI   回调地址，必须和第三方平台代码里传的【完全一致】
       - Scopes         勾选允许申请的权限，读数据一般是 read_api / read_repository / read_user
       - Confidential   有后端保管 secret 的应用勾选（保密客户端），更安全

C. 常见 scope（权限范围），按最小够用原则勾：
       - read_user        读用户基本信息
       - read_api         以只读方式访问 API（能列项目、读 commit，够你的需求用）
       - read_repository  读仓库内容（clone/读文件）
       - api              完整读写 API（权限过大，非必要不给）

D. 网络与地址：
       - 第三方平台的服务器要能访问到 GitLab 的地址
         （你的内网地址：http://gitlab-backup02.xiaopeng.local:18080/）
       - redirect_uri 指向第三方平台自己的回调接口，GitLab 要能把用户重定向过去。

所以「GitLab 侧要做的」其实就三件事：确认端点可用 → 注册应用拿到 client_id/secret →
勾好 redirect_uri 和 scope。剩下的流程都是第三方平台（Client）按标准去走。
"""
    )


def explain_scopes() -> None:
    _title("5. 补充：access_token、refresh_token、state 各是什么")
    _para(
        """
  • access_token   真正的「通行证」。调 API 时放在请求头 Authorization: Bearer <token>。
                   有有效期（GitLab 默认约 2 小时），过期就失效。
  • refresh_token  「续命凭证」。access_token 过期后，用它去 /oauth/token 换一张新的，
                   不用再打扰用户重新登录。
  • state          第 1 步 C 生成的随机串，第 3 步 G 原样带回，C 校验它一致，
                   用来防「CSRF 伪造回调」攻击。务必校验。
  • code           一次性、短时效的授权码，只能用来换 token，不能直接调 API。

记忆口诀：code 换 token，token 取数据；state 防伪造，refresh 续命。
"""
    )


def run() -> None:
    """learn 模式入口：按顺序讲完全部概念。"""
    print()
    print("欢迎来到 GitLab × OAuth2 概念讲解（离线模式，不会联网）")
    print("读完这部分后，建议再运行 simulate 模式亲眼看流程跑一遍。")
    explain_problem()
    explain_roles()
    explain_authorization_code_flow()
    explain_gitlab_side()
    explain_scopes()
    _title("讲解结束")
    _para(
        """
下一步：
    python -m gitlab_oauth2_demo simulate     # 本机模拟整个流程（无需凭证/浏览器）
    python -m gitlab_oauth2_demo live         # 对接真实 GitLab（需先注册应用拿到凭证）
"""
    )


# ---------------------------------------------------------------------------
# Web API 用：返回结构化数据（供 api_handlers.py 调用）
# ---------------------------------------------------------------------------

def get_sections() -> list:
    """返回 5 个知识点的结构化数据列表。

    每个元素为 dict: {"title": "...", "content": "..."}
    内容与 CLI `run()` 输出保持一致。
    """
    sections = [
        {
            "title": "1. OAuth2 到底解决什么问题？",
            "content": (
                "一句话：OAuth2 让「第三方平台」能在【用户授权】的前提下，代表用户去访问\n"
                "用户在【另一个系统】里的数据，而【全程不需要拿到用户的账号密码】。\n\n"
                "放到你的需求里：\n"
                "  • 「另一个系统」            = 公司内部 GitLab\n"
                "  • 「第三方平台」            = 提出需求、想拿数据的那个平台\n"
                "  • 「用户的数据」            = 该用户有权限访问的项目、仓库、commit 记录\n\n"
                "如果没有 OAuth2，第三方平台想拿数据只有两条糟糕的老路：\n"
                "  ✗ 方案A：让用户把 GitLab 账号密码告诉第三方平台。\n"
                "           —— 极度危险：密码泄露 = 整个 GitLab 账号被接管，且无法只给部分权限、无法随时撤销。\n"
                "  ✗ 方案B：让用户手动把 Personal Access Token 复制粘贴给第三方平台。\n"
                "           —— 权限粗糙、容易泄露、撤销麻烦，用户体验差。\n\n"
                "OAuth2 用「授权，而不是共享密码」的思路解决了这个问题：\n"
                "  ✓ 用户只在 GitLab 自己的登录页输入密码（第三方平台永远看不到密码）。\n"
                "  ✓ 用户可以只授予「读取项目」这类有限权限（scope）。\n"
                "  ✓ 第三方平台最终拿到的是一个有时效、可撤销、权限受限的「令牌 access_token」，\n"
                "    而不是密码。令牌泄露的影响远小于密码，且能随时吊销。"
            ),
        },
        {
            "title": "2. OAuth2 的四个角色（以及 GitLab 场景里谁是谁）",
            "content": (
                "OAuth2 规范里定义了四个角色。先记住抽象名字，再对应到你的场景：\n\n"
                "  ┌────────────────────────┬──────────────────────────┬────────────────────────────┐\n"
                "  │ OAuth2 术语            │ 通俗理解                 │ 你的 GitLab 场景里是谁      │\n"
                "  ├────────────────────────┼──────────────────────────┼────────────────────────────┤\n"
                "  │ Resource Owner         │ 资源的主人 = 用户本人    │ 登录 GitLab 的那个开发者    │\n"
                "  │ Client                 │ 想访问资源的第三方应用   │ 提出需求的第三方平台        │\n"
                "  │ Authorization Server   │ 负责「登录+发令牌」的一方│ GitLab（它的 /oauth/* 接口）│\n"
                "  │ Resource Server        │ 真正存放数据、按令牌放行 │ GitLab（它的 /api/v4/* 接口）│\n"
                "  └────────────────────────┴──────────────────────────┴────────────────────────────┘\n\n"
                "关键认知（很多人第一次学会卡在这）：\n"
                "  ★ 在 GitLab 场景里，「授权服务器」和「资源服务器」是【同一个 GitLab】，\n"
                "    只是它对外提供了两组不同用途的接口：\n"
                "        - 授权服务器职责：/oauth/authorize（让用户登录并同意授权）\n"
                "                          /oauth/token    （用授权码换 access_token）\n"
                "        - 资源服务器职责：/api/v4/projects、/api/v4/.../commits 等（拿令牌来换数据）\n\n"
                "  ★ 第三方平台（Client）在这里既不是 GitLab，也不是用户，它是「中间的申请方」。\n"
                "    它需要先在 GitLab 里「注册」自己，拿到一对身份凭证：client_id + client_secret。"
            ),
        },
        {
            "title": "3. 授权码流程（Authorization Code Flow）",
            "content": (
                "OAuth2 有好几种「流程（grant type）」，服务端到服务端、有后端的 Web 应用最常用、也最安全的是\n"
                "「授权码模式 Authorization Code」。GitLab 接第三方平台，用的就是它。\n\n"
                "完整的 6 步（U=用户，C=第三方平台，G=GitLab）：\n\n"
                "【第 0 步｜前置一次性准备】\n"
                "   第三方平台管理员先在 GitLab 里注册一个 OAuth 应用，填好回调地址 redirect_uri，\n"
                "   GitLab 发给它：client_id（公开）+ client_secret（保密）。这步只做一次。\n\n"
                "【第 1 步｜C 把用户「送」去 GitLab 登录】\n"
                "   用户在第三方平台点「用 GitLab 登录/授权」，第三方平台把浏览器重定向到：\n"
                "       GET http://<gitlab>/oauth/authorize\n"
                "           ?client_id=<应用ID>&redirect_uri=<回调地址>\n"
                "           &response_type=code&scope=read_api&state=<随机字符串>\n\n"
                "【第 2 步｜U 在 GitLab 上登录并点「同意授权」】\n"
                "   注意：用户是在 GitLab 自己的页面输密码，第三方平台全程看不到密码。\n\n"
                "【第 3 步｜G 把用户「送回」第三方平台，并夹带一张 code】\n"
                "   GitLab 重定向回第三方平台的 redirect_uri：\n"
                "       GET <回调地址>?code=<授权码>&state=<原样返回的随机串>\n"
                "   这个 code 是一次性的、很快过期的「临时凭证」，本身还不能拿数据。\n\n"
                "【第 4 步｜C 在后台用 code + secret 换 access_token】（关键，走后端、不经浏览器）\n"
                "       POST http://<gitlab>/oauth/token\n"
                "       body: client_id, client_secret, code, grant_type=authorization_code, redirect_uri\n"
                "   GitLab 校验通过后返回 access_token + refresh_token。\n\n"
                "【第 5 步｜C 拿 access_token 去调 GitLab API 取数据】\n"
                "       GET http://<gitlab>/api/v4/projects\n"
                "           Header: Authorization: Bearer <access_token>\n\n"
                "一句话串起来：\n"
                "   C 把 U 送去 G 登录 → G 发 code 回 C → C 用 code 私下换 token → C 拿 token 取数据。"
            ),
        },
        {
            "title": "4. GitLab 侧需要提供/配置什么？",
            "content": (
                "三方平台接入 GitLab OAuth2 时，GitLab 侧要提供哪些能力或配置？答案：\n\n"
                "A. GitLab 天生就是一个 OAuth2 授权服务器 + 资源服务器，无需额外装插件。\n"
                "   它内置了这些标准端点：\n"
                "       /oauth/authorize   授权端点（用户登录并同意）\n"
                "       /oauth/token       令牌端点（换 access_token / 刷新 token）\n"
                "       /oauth/revoke      吊销令牌\n"
                "       /api/v4/*          资源端点（受令牌保护的数据接口）\n\n"
                "B. 需要「注册一个 OAuth 应用」，产出 client_id / client_secret / redirect_uri。\n"
                "   注册位置有三种范围，按需选：\n"
                "       - 用户级：  用户设置 → Applications（个人自用）\n"
                "       - 群组级：  群组 → Settings → Applications\n"
                "       - 实例级：  管理员 Admin Area → Applications（面向全公司的第三方平台，通常用这个）\n\n"
                "C. 常见 scope（权限范围），按最小够用原则勾：\n"
                "       - read_user        读用户基本信息\n"
                "       - read_api         以只读方式访问 API（能列项目、读 commit）\n"
                "       - read_repository  读仓库内容（clone/读文件）\n"
                "       - api              完整读写 API（权限过大，非必要不给）\n\n"
                "D. 网络与地址：\n"
                "       - 第三方平台的服务器要能访问到 GitLab 的地址\n"
                "       - redirect_uri 指向第三方平台自己的回调接口，GitLab 要能把用户重定向过去。\n\n"
                "所以「GitLab 侧要做的」其实就三件事：确认端点可用 → 注册应用拿到 client_id/secret →\n"
                "勾好 redirect_uri 和 scope。剩下的流程都是第三方平台（Client）按标准去走。"
            ),
        },
        {
            "title": "5. access_token、refresh_token、state 各是什么",
            "content": (
                "  • access_token   真正的「通行证」。调 API 时放在请求头 Authorization: Bearer <token>。\n"
                "                   有有效期（GitLab 默认约 2 小时），过期就失效。\n"
                "  • refresh_token  「续命凭证」。access_token 过期后，用它去 /oauth/token 换一张新的，\n"
                "                   不用再打扰用户重新登录。\n"
                "  • state          第 1 步 C 生成的随机串，第 3 步 G 原样带回，C 校验它一致，\n"
                "                   用来防「CSRF 伪造回调」攻击。务必校验。\n"
                "  • code           一次性、短时效的授权码，只能用来换 token，不能直接调 API。\n\n"
                "记忆口诀：code 换 token，token 取数据；state 防伪造，refresh 续命。"
            ),
        },
    ]
    return sections
