"""
api_handlers.py —— API 端点处理逻辑

所有 /api/* 路由的业务逻辑在此模块实现。
每个 handler 函数接收 WebHandler 实例，负责：
  1. 解析请求参数
  2. 调用核心逻辑层（concepts / mock_flow / live_flow）
  3. 构造 JSON 响应并写回

各 handler 分别在 Task 2~4 逐步实现。
"""

import json
import secrets
import threading
import time

# --- Simulate 会话管理 ---
_sessions: dict = {}  # session_id -> {"session": SimulationSession, "created_at": float}
_sessions_lock = threading.Lock()
_cleanup_started = False

# --- Live 会话管理 ---
_live_session = None  # 当前 LiveSession 实例（同一时刻只支持一个授权流程）


def _current_redirect_uri(handler) -> str:
    """从当前 Web 控制台请求推断 OAuth 回调地址。"""
    host_header = handler.headers.get("Host", "localhost:5173")
    return f"http://{host_header}/callback"


def _start_cleanup_timer():
    """启动定时清理线程，每 60 秒清理过期会话（5 分钟无操作）。"""
    global _cleanup_started
    if _cleanup_started:
        return
    _cleanup_started = True

    def cleanup():
        while True:
            time.sleep(60)
            now = time.time()
            with _sessions_lock:
                expired = [sid for sid, info in _sessions.items()
                           if now - info["created_at"] > 300]
                for sid in expired:
                    del _sessions[sid]

    t = threading.Thread(target=cleanup, daemon=True)
    t.start()


def _send_json(handler, data: dict, status: int = 200) -> None:
    """通用 JSON 响应发送辅助函数。"""
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_json_body(handler):
    """从 POST 请求中读取 JSON body，解析失败返回 None 并发送 400。"""
    content_length = int(handler.headers.get("Content-Length", 0))
    if content_length == 0:
        return {}
    try:
        raw = handler.rfile.read(content_length)
        return json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        _send_json(handler, {"error": f"无效的 JSON: {e}"}, 400)
        return None


def handle_server_shutdown(handler) -> None:
    """POST /api/server/shutdown — 从 Web 页面停止本地教学服务。"""
    _send_json(handler, {"ok": True, "message": "服务正在停止，可以关闭这个页面。"})

    def stop_server():
        time.sleep(0.1)
        handler.server.shutdown()

    threading.Thread(target=stop_server, daemon=True).start()


def handle_learn(handler) -> None:
    """GET /api/learn — 返回 5 个知识点的结构化数据。"""
    from . import concepts
    sections = concepts.get_sections()
    _send_json(handler, {"sections": sections})


def handle_simulate_start(handler) -> None:
    """POST /api/simulate/start — 创建模拟会话。"""
    from .mock_flow import SimulationSession
    _start_cleanup_timer()

    session = SimulationSession()
    session_id = secrets.token_hex(8)
    with _sessions_lock:
        _sessions[session_id] = {"session": session, "created_at": time.time()}

    _send_json(handler, {
        "session_id": session_id,
        "total_steps": session.total_steps,
        "current_step": 0,
    })


def handle_simulate_step(handler) -> None:
    """POST /api/simulate/step — 执行模拟流程的下一步。"""
    body = _read_json_body(handler)
    if body is None:
        return
    session_id = body.get("session_id")
    if not session_id:
        _send_json(handler, {"error": "缺少 session_id"}, 400)
        return

    with _sessions_lock:
        info = _sessions.get(session_id)
    if not info:
        _send_json(handler, {"error": "会话不存在或已过期"}, 404)
        return

    info["created_at"] = time.time()  # 刷新过期时间
    step_data = info["session"].next_step()
    _send_json(handler, step_data)


def handle_simulate_all(handler) -> None:
    """POST /api/simulate/all — 一次获取全部步骤。"""
    from .mock_flow import SimulationSession
    _start_cleanup_timer()

    session = SimulationSession()
    session_id = secrets.token_hex(8)
    result = session.run_all()
    result["session_id"] = session_id
    _send_json(handler, result)


def handle_live_status(handler) -> None:
    """GET /api/live/status — 返回凭证配置状态。"""
    from . import config
    current_redirect = _current_redirect_uri(handler)
    config.REDIRECT_URI = current_redirect
    _send_json(handler, {
        "configured": config.is_configured(),
        "config_summary": config.get_summary() if config.is_configured() else "",
        "base_url": config.BASE_URL,
        "redirect_uri": current_redirect,
    })


def handle_live_config(handler) -> None:
    """POST /api/live/config — 前端提交凭证配置。"""
    from . import config
    body = _read_json_body(handler)
    if body is None:
        return

    if body.get("reset"):
        config.reset()
        _send_json(handler, {"ok": True, "message": "配置已重置"})
        return

    config.update_from_dict(body)
    _send_json(handler, {"ok": True})


def handle_live_authorize(handler) -> None:
    """POST /api/live/authorize — 创建 LiveSession，返回授权 URL。"""
    from . import config
    from .live_flow import LiveSession

    if not config.is_configured():
        _send_json(handler, {"error": "凭证未配置", "suggestion": "请先在 Live 页面填写凭证配置"}, 400)
        return

    # 更新 redirect_uri 以使用当前 Web 控制台端口的 /callback。
    config.REDIRECT_URI = _current_redirect_uri(handler)

    session = LiveSession()
    # 存储 live session（全局唯一，同一时刻只支持一个授权流程）
    global _live_session
    _live_session = session

    _send_json(handler, {
        "authorize_url": session.get_authorize_url(),
        "state": session.state,
    })


def handle_live_result(handler) -> None:
    """GET /api/live/result — 返回授权完成后的结果。"""
    global _live_session
    if _live_session is None:
        _send_json(handler, {"status": "waiting"})
        return
    _send_json(handler, _live_session.get_result())


def handle_live_star_demo(handler) -> None:
    """POST /api/live/star-demo — 执行一次可回滚的写权限演示。"""
    global _live_session
    if _live_session is None or _live_session.status != "success":
        _send_json(handler, {"ok": False, "error": "请先完成 OAuth2 授权"}, 400)
        return

    body = _read_json_body(handler)
    if body is None:
        return
    result = _live_session.run_star_demo(body.get("project_id"))
    _send_json(handler, result, 200 if result.get("ok") else 400)


def handle_live_branch_demo(handler) -> None:
    """POST /api/live/branch-demo — 执行一次可回滚的分支写操作演示。"""
    global _live_session
    if _live_session is None or _live_session.status != "success":
        _send_json(handler, {"ok": False, "error": "请先完成 OAuth2 授权"}, 400)
        return

    body = _read_json_body(handler)
    if body is None:
        return
    result = _live_session.run_branch_demo(body.get("project_id"))
    _send_json(handler, result, 200 if result.get("ok") else 400)




def handle_live_full_demo(handler) -> None:
    """POST /api/live/full-demo — 执行临时群组/项目等综合 CRUD 演示。"""
    global _live_session
    if _live_session is None or _live_session.status != "success":
        _send_json(handler, {"ok": False, "error": "请先完成 OAuth2 授权"}, 400)
        return

    result = _live_session.run_full_demo()
    _send_json(handler, result, 200 if result.get("ok") else 400)


def handle_live_full_demo_cleanup(handler) -> None:
    """POST /api/live/full-demo-cleanup — 删除综合演示创建的临时资源。"""
    global _live_session
    if _live_session is None or _live_session.status != "success":
        _send_json(handler, {"ok": False, "error": "请先完成 OAuth2 授权"}, 400)
        return

    result = _live_session.delete_full_demo_resources()
    _send_json(handler, result, 200 if result.get("ok") else 400)


def handle_live_refresh_token(handler) -> None:
    """POST /api/live/refresh-token — 用 refresh_token 静默换新 access_token。"""
    global _live_session
    if _live_session is None or _live_session.status not in ("success", "revoked"):
        _send_json(handler, {"ok": False, "error": "请先完成 OAuth2 授权"}, 400)
        return

    result = _live_session.refresh_access_token()
    _send_json(handler, result, 200 if result.get("ok") else 400)


def handle_live_revoke_token(handler) -> None:
    """POST /api/live/revoke-token — 撤销当前 access_token 并验证其失效。"""
    global _live_session
    if _live_session is None or _live_session.status not in ("success", "revoked"):
        _send_json(handler, {"ok": False, "error": "请先完成 OAuth2 授权"}, 400)
        return

    result = _live_session.revoke_access_token()
    _send_json(handler, result, 200 if result.get("ok") else 400)


def handle_callback(handler) -> None:
    """GET /callback — 处理 GitLab 授权回调。"""
    import urllib.parse
    global _live_session

    parsed = urllib.parse.urlparse(handler.path)
    params = dict(urllib.parse.parse_qsl(parsed.query))

    if "error" in params:
        # GitLab 返回错误
        if _live_session:
            _live_session.status = "error"
            _live_session.error = f"GitLab 拒绝授权: {params.get('error')}"
            _live_session.suggestion = "用户拒绝了授权请求，或 OAuth 应用配置有误"
        html = ("<html><body style='font-family:sans-serif;text-align:center;padding:2rem'>"
                f"<h2>❌ 授权失败</h2><p>{params.get('error', '未知错误')}</p>"
                "<p>请关闭此页面，回到控制台查看详情。</p></body></html>")
    elif _live_session is None:
        html = ("<html><body style='font-family:sans-serif;text-align:center;padding:2rem'>"
                "<h2>⚠️ 无活跃授权会话</h2>"
                "<p>请先在控制台点击「开始授权」。</p></body></html>")
    else:
        code = params.get("code", "")
        state = params.get("state", "")
        _live_session.handle_callback(code, state)
        if _live_session.status == "success":
            html = ("<html><body style='font-family:sans-serif;text-align:center;padding:2rem'>"
                    "<h2>✅ 授权成功！</h2>"
                    "<p>已获取到 access_token，请关闭此页面回到控制台查看结果。</p></body></html>")
        else:
            html = ("<html><body style='font-family:sans-serif;text-align:center;padding:2rem'>"
                    f"<h2>❌ 授权处理失败</h2><p>{_live_session.error or '未知错误'}</p>"
                    "<p>请关闭此页面，回到控制台查看详情。</p></body></html>")

    body = html.encode("utf-8")
    try:
        handler.send_response(200)
        handler.send_header("Content-Type", "text/html; charset=utf-8")
        handler.send_header("Content-Length", str(len(body)))
        handler.end_headers()
        handler.wfile.write(body)
    except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
        # 浏览器在 OAuth 回调页快速关闭或重试时会断开连接，服务端状态已经处理完毕。
        return
