"""
web_server.py —— HTTP 服务器 + 路由分发

基于 Python 标准库 http.server 实现，满足 FR-006 零依赖约束。
路由设计遵循 design.md 中的 API 设计规约。
"""

import http.server
import sys
import webbrowser

from . import api_handlers
from . import static


class FastStopHTTPServer(http.server.ThreadingHTTPServer):
    """请求放到 daemon 线程里处理，Ctrl+C 时主线程能立即退出。"""

    daemon_threads = True
    block_on_close = False


class WebHandler(http.server.BaseHTTPRequestHandler):
    """请求路由器：将请求分发到静态资源或 API 处理函数。"""

    def do_GET(self):  # noqa: N802
        path = self.path.split("?")[0]  # 去掉 query string

        # 静态资源路由
        if path == "/":
            self._send_text(static.INDEX_HTML, "text/html; charset=utf-8")
        elif path == "/static/style.css":
            self._send_text(static.STYLE_CSS, "text/css; charset=utf-8")
        elif path == "/static/app.js":
            self._send_text(static.APP_JS, "application/javascript; charset=utf-8")
        # API 路由
        elif path == "/api/learn":
            api_handlers.handle_learn(self)
        elif path == "/api/live/status":
            api_handlers.handle_live_status(self)
        elif path == "/api/live/users":
            api_handlers.handle_live_users(self)
        elif path == "/api/live/user":
            api_handlers.handle_live_user_detail(self)
        elif path == "/callback":
            api_handlers.handle_callback(self)
        else:
            self._send_404()

    def do_POST(self):  # noqa: N802
        path = self.path.split("?")[0]

        if path == "/api/simulate/start":
            api_handlers.handle_simulate_start(self)
        elif path == "/api/simulate/step":
            api_handlers.handle_simulate_step(self)
        elif path == "/api/simulate/all":
            api_handlers.handle_simulate_all(self)
        elif path == "/api/live/config":
            api_handlers.handle_live_config(self)
        elif path == "/api/live/authorize":
            api_handlers.handle_live_authorize(self)
        elif path == "/api/live/forget-user":
            api_handlers.handle_live_forget_user(self)
        elif path == "/api/live/star-demo":
            api_handlers.handle_live_star_demo(self)
        elif path == "/api/live/branch-demo":
            api_handlers.handle_live_branch_demo(self)
        elif path == "/api/live/refresh-token":
            api_handlers.handle_live_refresh_token(self)
        elif path == "/api/live/revoke-token":
            api_handlers.handle_live_revoke_token(self)
        elif path == "/api/live/full-demo":
            api_handlers.handle_live_full_demo(self)
        elif path == "/api/live/full-demo-cleanup":
            api_handlers.handle_live_full_demo_cleanup(self)
        elif path == "/api/server/shutdown":
            api_handlers.handle_server_shutdown(self)
        else:
            self._send_404()

    def _send_text(self, content: str, content_type: str) -> None:
        """发送文本内容。"""
        body = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_404(self) -> None:
        """404 Not Found。"""
        import json
        body = json.dumps({"error": "Not Found", "path": self.path}, ensure_ascii=False).encode("utf-8")
        self.send_response(404)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        """精简日志输出，不使用默认的 stderr 格式。"""
        sys.stderr.write(f"  [{self.log_date_time_string()}] {format % args}\n")


def start(port: int = 5173) -> None:
    """启动 HTTP 服务器。

    Args:
        port: 监听端口，默认 5173。
    """
    host = "0.0.0.0"
    url = f"http://localhost:{port}"

    try:
        server = FastStopHTTPServer((host, port), WebHandler)
    except OSError as e:
        # 端口占用（Linux errno 98, macOS errno 48）
        if e.errno in (98, 48) or "Address already in use" in str(e):
            print(f"❌ 端口 {port} 已被占用。请换一个端口：")
            print(f"   python -m gitlab_oauth2_demo --port {port + 1}")
            sys.exit(1)
        raise

    print()
    print("=" * 60)
    print(f"  GitLab × OAuth2 教学控制台已启动")
    print(f"  访问地址: {url}")
    print(f"  按 Ctrl+C 或点击页面右上角“停止服务”停止")
    print("=" * 60)
    print()

    # 尝试自动打开浏览器
    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        server.serve_forever(poll_interval=0.1)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("\n  服务已停止，端口已释放。")
