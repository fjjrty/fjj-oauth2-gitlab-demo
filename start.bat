@echo off
REM start.bat —— Windows 启动脚本（放在仓库最外层）
REM
REM 用法：
REM   start.bat                # 启动 Web 控制台（默认端口 5173）
REM   start.bat --port 8080    # 指定端口启动 Web 控制台
REM   start.bat learn          # CLI 模式：纯讲解 OAuth2 概念（离线）
REM   start.bat simulate       # CLI 模式：本机模拟授权码流程（离线）
REM   start.bat live           # CLI 模式：对接真实 GitLab（需先配置凭证，见 config.py）
REM
REM 所有参数原样转发给 `python -m gitlab_oauth2_demo`。

setlocal
cd /d "%~dp0"

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python -m gitlab_oauth2_demo %*
    goto :eof
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 -m gitlab_oauth2_demo %*
    goto :eof
)

echo [错误] 未找到 python，请先安装 Python 3.7+ 并加入 PATH
exit /b 1
