@echo off
chcp 65001 >nul
title DeerFlow 启动器
setlocal enabledelayedexpansion

echo.
echo   ╔══════════════════════════════════════╗
echo   ║        DeerFlow 一键启动器           ║
echo   ╚══════════════════════════════════════╝
echo.

:: 切换到脚本所在目录的上级（即 DeerFlow 根目录）
cd /d "%~dp0.."
set "DEERFLOW_DIR=%CD%"
echo   工作目录: %DEERFLOW_DIR%
echo.

:: 创建日志目录
if not exist "%DEERFLOW_DIR%\logs" mkdir "%DEERFLOW_DIR%\logs"

:: 日志文件
set LOGFILE=%DEERFLOW_DIR%\logs\startup.log
echo [%date% %time%] ===== DeerFlow 启动 ===== > "%LOGFILE%"

:: ============================================================
:: 释放端口
:: ============================================================
echo [%date% %time%] 释放端口 8000... >> "%LOGFILE%"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000 "') do (
    taskkill /F /PID %%a >nul 2>&1
)
echo [%date% %time%] 释放端口 3000... >> "%LOGFILE%"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":3000 "') do (
    taskkill /F /PID %%a >nul 2>&1
)

:: ============================================================
:: 启动后端
:: ============================================================
echo.
echo   ==================================================
echo     [1/2] 启动后端服务...
echo   ==================================================
echo [%date% %time%] 启动后端服务... >> "%LOGFILE%"

set BACKEND_OK=0

:: 先尝试 Docker 启动
if exist "%DEERFLOW_DIR%\docker\docker-compose-dev.yaml" (
    echo   [*] 检测到 Docker 配置...
    cd /d "%DEERFLOW_DIR%\docker"
    docker compose -f docker-compose-dev.yaml up -d >> "%LOGFILE%" 2>&1
    if !errorlevel! equ 0 (
        echo   [+] Docker 后端启动成功
        echo [%date% %time%] Docker 后端启动成功 >> "%LOGFILE%"
        set BACKEND_OK=1
        goto :start_frontend
    ) else (
        echo   [!] Docker 启动失败，改用 Python 直接启动...
    )
)

:: Python 直接启动
echo   [*] 使用 Python 启动后端...
cd /d "%DEERFLOW_DIR%\backend"

:: 检查 uvicorn
python -m uvicorn --version >nul 2>&1
if !errorlevel! neq 0 (
    echo   [*] 安装后端依赖...
    pip install -e . >> "%LOGFILE%" 2>&1
)

:: 后台启动后端
echo   [*] 启动 uvicorn 服务...
start "DeerFlow-Backend" /MIN cmd /c "cd /d "%DEERFLOW_DIR%\backend" && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > "%DEERFLOW_DIR%\logs\backend.log" 2>&1"

:: 等待后端就绪（最多等 60 秒）
echo   [*] 等待后端就绪...
for /l %%i in (1,1,30) do (
    timeout /t 2 /nobreak >nul
    >nul 2>&1 curl -s http://localhost:8000/docs
    if !errorlevel! equ 0 (
        set BACKEND_OK=1
        goto :backend_ready
    )
)
:backend_ready
if !BACKEND_OK! equ 1 (
    echo   [+] 后端已就绪 ^(端口 8000^)
    echo [%date% %time%] 后端已就绪 >> "%LOGFILE%"
) else (
    echo   [!] 后端启动超时，继续启动前端...
    echo [%date% %time%] 后端启动超时 >> "%LOGFILE%"
)

:: ============================================================
:: 启动前端
:: ============================================================
:start_frontend
echo.
echo   ==================================================
echo     [2/2] 启动前端服务...
echo   ==================================================
echo [%date% %time%] 启动前端服务... >> "%LOGFILE%"

cd /d "%DEERFLOW_DIR%"
set FRONTEND_OK=0

:: 检查 pnpm
where pnpm >nul 2>&1
if !errorlevel! neq 0 (
    echo   [X] 未找到 pnpm，请安装 Node.js 和 pnpm
    echo [%date% %time%] 错误：未找到 pnpm >> "%LOGFILE%"
    goto :show_result
)

:: 检查 node_modules
if not exist "%DEERFLOW_DIR%\node_modules" (
    echo   [*] 安装前端依赖（首次启动，可能需要几分钟）...
    echo [%date% %time%] 安装前端依赖... >> "%LOGFILE%"
    call pnpm install --no-frozen-lockfile >> "%LOGFILE%" 2>&1
    if !errorlevel! neq 0 (
        echo   [X] 依赖安装失败，请检查日志
        echo [%date% %time%] 依赖安装失败 >> "%LOGFILE%"
        goto :show_result
    )
)

:: 后台启动前端
echo   [*] 启动 Next.js 开发服务器...
start "DeerFlow-Frontend" /MIN cmd /c "cd /d "%DEERFLOW_DIR%" && pnpm --filter deer-flow-frontend dev > "%DEERFLOW_DIR%\logs\frontend.log" 2>&1"

:: 等待前端就绪（最多等 120 秒）
echo   [*] 等待前端就绪...
for /l %%i in (1,1,60) do (
    timeout /t 2 /nobreak >nul
    >nul 2>&1 curl -s http://localhost:3000
    if !errorlevel! equ 0 (
        set FRONTEND_OK=1
        goto :frontend_ready
    )
)
:frontend_ready
if !FRONTEND_OK! equ 1 (
    echo   [+] 前端已就绪 ^(端口 3000^)
    echo [%date% %time%] 前端已就绪 >> "%LOGFILE%"
) else (
    echo   [!] 前端启动超时
    echo [%date% %time%] 前端启动超时 >> "%LOGFILE%"
)

:: ============================================================
:: 显示结果
:: ============================================================
:show_result
echo.
echo   ==================================================
echo     📋 启动结果
echo   ==================================================
if !BACKEND_OK! equ 1 (
    echo   后端: [OK] 已启动
) else (
    echo   后端: [--] 未启动
)
if !FRONTEND_OK! equ 1 (
    echo   前端: [OK] 已启动
) else (
    echo   前端: [--] 未启动
)

echo.
if !BACKEND_OK! equ 1 (
    echo   API 文档: http://localhost:8000/docs
)
if !FRONTEND_OK! equ 1 (
    echo   前端页面: http://localhost:3000
    start http://localhost:3000
)

echo.
echo   ==================================================
echo   日志文件: %LOGFILE%
echo   关闭此窗口即可停止所有服务
echo   ==================================================
echo.

:: 保持窗口打开
pause
endlocal
