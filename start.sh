#!/usr/bin/env bash
# start.sh —— 项目启动脚本（放在仓库最外层）
#
# 用法：
#   ./start.sh                # 启动 Web 控制台（默认端口 5173）
#   ./start.sh --port 8080    # 指定端口启动 Web 控制台
#   ./start.sh learn          # CLI 模式：纯讲解 OAuth2 概念（离线）
#   ./start.sh simulate       # CLI 模式：本机模拟授权码流程（离线）
#   ./start.sh live           # CLI 模式：对接真实 GitLab（需先配置凭证，见 config.py）
#
# 所有参数原样转发给 `python -m gitlab_oauth2_demo`。

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ 未找到 python3，请先安装 Python 3.7+" >&2
    exit 1
fi

exec python3 -m gitlab_oauth2_demo "$@"
