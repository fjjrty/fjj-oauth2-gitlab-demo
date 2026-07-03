@echo off
REM start.bat —— 统一启动脚本
REM
REM 用法：
REM   start.bat    # 启动 Web 控制台（默认端口 5173）
REM
REM 启动后在浏览器访问 http://localhost:5173

setlocal
cd /d "%~dp0"

if not "%~1"=="" (
    echo [提示] start.bat 现在统一只启动 Web 控制台，已忽略命令行参数：%*
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python -m gitlab_oauth2_demo
    goto :eof
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 -m gitlab_oauth2_demo
    goto :eof
)

echo [错误] 未找到 python，请先安装 Python 3.7+ 并加入 PATH
exit /b 1
