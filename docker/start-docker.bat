@echo off
chcp 65001 >nul 2>&1
setlocal EnableDelayedExpansion

echo ============================================
echo   DeerFlow Docker 启动脚本 (Windows)
echo ============================================
echo.

REM 检查 Docker 是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo [错误] Docker 未安装或未在 PATH 中
    echo 请先安装 Docker Desktop: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM 检查 Docker 是否正在运行
docker info >nul 2>&1
if errorlevel 1 (
    echo [错误] Docker 未运行
    echo 请先启动 Docker Desktop
    pause
    exit /b 1
)

echo [✓] Docker 已安装并运行
echo.

REM 切换到项目根目录
cd /d "%~dp0.."

REM 检查 .env 文件是否存在
if not exist ".env" (
    echo [警告] .env 文件不存在，从 .env.example 创建...
    copy ".env.example" ".env"
    echo [✓] 已创建 .env 文件
    echo [提示] 请编辑 .env 文件配置你的 API Key 等信息
    echo.
)

REM 检查 config.yaml 文件是否存在
if not exist "config.yaml" (
    echo [警告] config.yaml 文件不存在，从 config.example.yaml 创建...
    copy "config.example.yaml" "config.yaml"
    echo [✓] 已创建 config.yaml 文件
    echo.
)

echo ============================================
echo   选择启动模式:
echo ============================================
echo.
echo   1) 基础模式 (前端 + 后端 + Nginx)
echo   2) 完整模式 (前端 + 后端 + Nginx + Sandbox)
echo   3) 开发模式 (前端 + 后端，不使用 Nginx)
echo   4) 停止所有服务
echo   5) 查看服务状态
echo   6) 查看日志
echo.
set /p choice=请选择 (1-6): 

if "%choice%"=="1" goto :basic
if "%choice%"=="2" goto :full
if "%choice%"=="3" goto :dev
if "%choice%"=="4" goto :stop
if "%choice%"=="5" goto :status
if "%choice%"=="6" goto :logs
echo 无效选择
pause
exit /b 1

:basic
echo.
echo [启动] 基础模式 - 前端 + 后端 + Nginx
docker compose -f docker/docker-compose-windows.yaml up -d --build
goto :done

:full
echo.
echo [启动] 完整模式 - 前端 + 后端 + Nginx + Sandbox
docker compose -f docker/docker-compose-windows.yaml --profile with-sandbox up -d --build
goto :done

:dev
echo.
echo [启动] 开发模式 - 前端 + 后端 (不使用 Nginx)
docker compose -f docker/docker-compose-windows.yaml up -d frontend backend --build
goto :done

:stop
echo.
echo [停止] 停止所有 DeerFlow 服务...
docker compose -f docker/docker-compose-windows.yaml down
echo [✓] 所有服务已停止
pause
exit /b 0

:status
echo.
echo [状态] DeerFlow 服务状态:
docker compose -f docker/docker-compose-windows.yaml ps
pause
exit /b 0

:logs
echo.
echo [日志] DeerFlow 服务日志 (Ctrl+C 退出):
docker compose -f docker/docker-compose-windows.yaml logs -f
exit /b 0

:done
echo.
echo ============================================
echo   DeerFlow 已启动!
echo ============================================
echo.
echo   前端地址: http://localhost:3000
echo   后端 API: http://localhost:8000
echo   Nginx:   http://localhost:80
echo.
echo   查看日志: docker compose -f docker/docker-compose-windows.yaml logs -f
echo   停止服务: docker compose -f docker/docker-compose-windows.yaml down
echo.
pause