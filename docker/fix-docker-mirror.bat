@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo   修复 Docker 镜像仓库配置
echo ============================================
echo.

REM 停止 Docker Desktop
echo [1/4] 停止 Docker Desktop...
taskkill /F /IM "Docker Desktop.exe" >nul 2>&1
timeout /t 5 /nobreak >nul

REM 备份并修改 daemon.json
echo [2/4] 备份并修改 Docker 配置...
if exist "%USERPROFILE%\.docker\daemon.json" (
    copy "%USERPROFILE%\.docker\daemon.json" "%USERPROFILE%\.docker\daemon.json.bak" >nul
    echo        已备份原配置到 daemon.json.bak
)

REM 写入新的配置 - 使用 Docker Hub 官方源（或可用的国内镜像）
echo {
echo   "builder": {
echo     "gc": {
echo       "defaultKeepStorage": "20GB",
echo       "enabled": true
echo     }
echo   },
echo   "experimental": false
echo } > "%USERPROFILE%\.docker\daemon.json"

echo        已写入新配置（移除不可用的镜像源）

REM 启动 Docker Desktop
echo [3/4] 启动 Docker Desktop...
start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
echo        等待 Docker 启动...
timeout /t 30 /nobreak >nul

REM 测试
echo [4/4] 测试 Docker 镜像拉取...
docker pull hello-world:latest 2>&1
if errorlevel 1 (
    echo.
    echo [警告] 镜像拉取仍然失败，可能需要配置代理或更换镜像源
    echo.
    echo 你可以尝试：
    echo   1. 检查网络连接
    echo   2. 配置 Docker 代理（如果你有代理）
    echo   3. 使用其他国内镜像源
) else (
    echo.
    echo [OK] Docker 镜像仓库配置成功！
)

echo.
pause