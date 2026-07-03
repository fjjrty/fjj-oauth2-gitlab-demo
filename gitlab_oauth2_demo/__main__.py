"""
__main__.py —— 命令行入口，串联三种学习模式。

用法：
    python -m gitlab_oauth2_demo learn        # 纯讲解 OAuth2 概念（离线）
    python -m gitlab_oauth2_demo simulate     # 本机模拟整个授权码流程（离线、无需凭证）
    python -m gitlab_oauth2_demo live         # 对接真实 GitLab 跑一遍（需先配好凭证）

可选参数：
    simulate 默认是“分步等回车”的交互模式；加 --no-pause 可一口气跑完（适合自动化/快速浏览）：
        python -m gitlab_oauth2_demo simulate --no-pause

不带参数时，打印帮助。
"""

import sys


def _print_help() -> None:
    print(__doc__.strip())
    print()
    print("推荐学习顺序：learn -> simulate -> live")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        _print_help()
        return 0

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

    print(f"未知模式：{mode!r}\n")
    _print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
