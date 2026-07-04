#!/usr/bin/env bash
# start-mac.sh - macOS startup script for the Web console.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ $# -gt 0 ]]; then
    echo "[提示] start-mac.sh 现在统一只启动 Web 控制台，已忽略命令行参数：$*"
fi

PYTHON_BIN=""
for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 7) else 1)' >/dev/null 2>&1; then
            PYTHON_BIN="$candidate"
            break
        fi
    fi
done

if [[ -z "$PYTHON_BIN" ]]; then
    echo "[错误] 未找到 Python 3.7+，请先安装 Python 3.7+ 并加入 PATH"
    exit 1
fi

echo "[信息] 使用 $("$PYTHON_BIN" --version) 启动 Web 控制台"
echo "[信息] 启动后在浏览器访问 http://localhost:5173"
exec "$PYTHON_BIN" -m gitlab_oauth2_demo
