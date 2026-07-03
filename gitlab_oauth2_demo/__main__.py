"""
__main__.py —— 命令行入口

用法：
    python -m gitlab_oauth2_demo                 # 启动 Web 控制台（默认端口 5173）
    python -m gitlab_oauth2_demo --port 8080     # 指定端口启动 Web 控制台

    # CLI 模式（保持向后兼容）：
    python -m gitlab_oauth2_demo learn           # 纯讲解 OAuth2 概念（离线）
    python -m gitlab_oauth2_demo simulate        # 本机模拟整个授权码流程（离线、无需凭证）
    python -m gitlab_oauth2_demo live            # 对接真实 GitLab 跑一遍（需先配好凭证）

可选参数：
    --port PORT    指定 Web 控制台监听端口（默认 5173）
    --no-pause     simulate 模式下一口气跑完（不等回车）

推荐使用方式：直接运行 `python -m gitlab_oauth2_demo` 打开 Web 控制台，
在浏览器中切换 learn / simulate / live 三种模式。
"""

import sys


def _print_help() -> None:
    print(__doc__.strip())


def _parse_port(argv: list) -> int:
    """从参数列表中解析 --port 值，返回端口号。"""
    port = 5173
    i = 0
    while i < len(argv):
        if argv[i] == "--port" and i + 1 < len(argv):
            try:
                port = int(argv[i + 1])
            except ValueError:
                print(f"❌ 无效的端口号：{argv[i + 1]}")
                sys.exit(1)
            break
        elif argv[i].startswith("--port="):
            try:
                port = int(argv[i].split("=", 1)[1])
            except ValueError:
                print(f"❌ 无效的端口号：{argv[i]}")
                sys.exit(1)
            break
        i += 1
    return port


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    # 帮助
    if argv and argv[0] in ("-h", "--help", "help"):
        _print_help()
        return 0

    # CLI 子命令模式（向后兼容）
    if argv and argv[0] in ("learn", "simulate", "live"):
        mode = argv[0]
        rest = argv[1:]

        if mode == "learn":
            from . import concepts
            concepts.run()
            return 0

        if mode == "simulate":
            from . import mock_flow
            interactive = "--no-pause" not in rest
            mock_flow.run(interactive=interactive)
            return 0

        if mode == "live":
            from . import live_flow
            live_flow.run()
            return 0

    # 默认行为：启动 Web 控制台
    # 检查是否有未知的子命令（第一个参数不是 --port 且不以 - 开头）
    if argv and not argv[0].startswith("-") and argv[0] not in ("learn", "simulate", "live"):
        print(f"未知模式：{argv[0]!r}\n")
        _print_help()
        return 2

    port = _parse_port(argv)
    from . import web_server
    web_server.start(port=port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
