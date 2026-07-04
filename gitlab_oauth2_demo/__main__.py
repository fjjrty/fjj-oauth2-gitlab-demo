"""
__main__.py —— Web 控制台入口

统一启动方式：运行仓库根目录的 start.bat（Windows）或 start-mac.sh（macOS）。

内部仍支持：
    python -m gitlab_oauth2_demo             # 启动 Web 控制台（默认端口 5173）
    python -m gitlab_oauth2_demo --port 8080 # 指定端口启动 Web 控制台

学习、模拟、真实授权都在 Web 控制台页面里完成，不再通过命令行模式切换。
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
                print(f"无效的端口号：{argv[i + 1]}")
                sys.exit(1)
            break
        if argv[i].startswith("--port="):
            try:
                port = int(argv[i].split("=", 1)[1])
            except ValueError:
                print(f"无效的端口号：{argv[i]}")
                sys.exit(1)
            break
        i += 1
    return port


def _has_only_port_args(argv: list) -> bool:
    """只允许内部端口参数，避免重新暴露命令行模式。"""
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--port" and i + 1 < len(argv):
            i += 2
            continue
        if arg.startswith("--port="):
            i += 1
            continue
        return False
    return True


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    if argv and argv[0] in ("-h", "--help", "help"):
        _print_help()
        return 0

    if not _has_only_port_args(argv):
        print("现在统一通过 Web 控制台使用，不再支持命令行模式参数。")
        print("请直接运行 start.bat（Windows）或 ./start-mac.sh（macOS）。")
        return 2

    port = _parse_port(argv)
    from . import web_server
    web_server.start(port=port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
