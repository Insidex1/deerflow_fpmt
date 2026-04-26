@echo off
REM 设置 Docker Compose 所需的环境变量
set HOME=%USERPROFILE%
set DEER_FLOW_CONFIG_PATH=E:\DeerFlow\config.yaml
set DEER_FLOW_EXTENSIONS_CONFIG_PATH=E:\DeerFlow\extensions_config.json
set DEER_FLOW_HOME=E:\DeerFlow\backend\.deer-flow
set DEER_FLOW_DOCKER_SOCKET=\\.\pipe\docker_engine
set DEER_FLOW_REPO_ROOT=E:\DeerFlow
set BETTER_AUTH_SECRET=deerflow-secret-key
set PORT=2026

echo Environment variables set successfully!
echo Starting DeerFlow with Docker Compose...
cd /d E:\DeerFlow
docker compose -f docker\docker-compose.yaml up -d