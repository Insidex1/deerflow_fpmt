@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo   DeerFlow Docker 镜像拉取脚本
echo ============================================
echo.
echo 检查已有镜像...
echo.

REM 检查已有镜像
set NEED_NODE=1
set NEED_PYTHON=1
set NEED_UV=1
set NEED_DOCKER_CLI=1
set NEED_NGINX=1

docker images --format "{{.Repository}}:{{.Tag}}" | findstr "node:22-alpine" >nul && set NEED_NODE=0
docker images --format "{{.Repository}}:{{.Tag}}" | findstr "python:3.12-slim-bookworm" >nul && set NEED_PYTHON=0
docker images --format "{{.Repository}}:{{.Tag}}" | findstr "astral-sh/uv:0.7.20" >nul && set NEED_UV=0
docker images --format "{{.Repository}}:{{.Tag}}" | findstr "docker:cli" >nul && set NEED_DOCKER_CLI=0
docker images --format "{{.Repository}}:{{.Tag}}" | findstr "nginx:alpine" >nul && set NEED_NGINX=0

echo 已有镜像：
if %NEED_NODE%==0 echo   [OK] node:22-alpine
if %NEED_PYTHON%==0 echo   [OK] python:3.12-slim-bookworm
if %NEED_UV%==0 echo   [OK] ghcr.io/astral-sh/uv:0.7.20
if %NEED_DOCKER_CLI%==0 echo   [OK] docker:cli
if %NEED_NGINX%==0 echo   [OK] nginx:alpine
echo.
echo 需要拉取的镜像：
if %NEED_NODE%==1 echo   [..] node:22-alpine
if %NEED_PYTHON%==1 echo   [..] python:3.12-slim-bookworm
if %NEED_UV%==1 echo   [..] ghcr.io/astral-sh/uv:0.7.20
if %NEED_DOCKER_CLI%==1 echo   [..] docker:cli
if %NEED_NGINX%==1 echo   [..] nginx:alpine
echo.

if %NEED_NODE%==1 (
    echo ============================================
    echo   拉取 node:22-alpine (前端基础镜像)
    echo ============================================
    docker pull node:22-alpine
    if errorlevel 1 (
        echo [FAIL] node:22-alpine 拉取失败
        pause
        exit /b 1
    )
    echo [OK] node:22-alpine 拉取成功
    echo.
)

if %NEED_PYTHON%==1 (
    echo ============================================
    echo   拉取 python:3.12-slim-bookworm (后端基础镜像)
    echo ============================================
    docker pull python:3.12-slim-bookworm
    if errorlevel 1 (
        echo [FAIL] python:3.12-slim-bookworm 拉取失败
        pause
        exit /b 1
    )
    echo [OK] python:3.12-slim-bookworm 拉取成功
    echo.
)

if %NEED_UV%==1 (
    echo ============================================
    echo   拉取 ghcr.io/astral-sh/uv:0.7.20 (Python包管理工具)
    echo ============================================
    docker pull ghcr.io/astral-sh/uv:0.7.20
    if errorlevel 1 (
        echo [FAIL] ghcr.io/astral-sh/uv:0.7.20 拉取失败
        pause
        exit /b 1
    )
    echo [OK] ghcr.io/astral-sh/uv:0.7.20 拉取成功
    echo.
)

if %NEED_DOCKER_CLI%==1 (
    echo ============================================
    echo   拉取 docker:cli (Docker in Docker)
    echo ============================================
    docker pull docker:cli
    if errorlevel 1 (
        echo [FAIL] docker:cli 拉取失败
        pause
        exit /b 1
    )
    echo [OK] docker:cli 拉取成功
    echo.
)

if %NEED_NGINX%==1 (
    echo ============================================
    echo   拉取 nginx:alpine (反向代理)
    echo ============================================
    docker pull nginx:alpine
    if errorlevel 1 (
        echo [FAIL] nginx:alpine 拉取失败
        pause
        exit /b 1
    )
    echo [OK] nginx:alpine 拉取成功
    echo.
)

echo ============================================
echo   所有镜像拉取完成！
echo ============================================
echo.
echo 当前镜像列表：
docker images
echo.
echo 下一步：运行 docker compose 构建
echo   cd /d E:\DeerFlow
echo   set DEER_FLOW_ROOT=E:\DeerFlow
echo   docker compose -f docker/docker-compose-dev.yaml up -d --build
echo.
pause