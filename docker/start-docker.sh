#!/bin/bash
# DeerFlow Docker 启动脚本 (Linux/Mac)

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "============================================"
echo "  DeerFlow Docker 启动脚本"
echo "============================================"
echo

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}[错误] Docker 未安装${NC}"
    echo "请先安装 Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# 检查 Docker 是否正在运行
if ! docker info &> /dev/null; then
    echo -e "${RED}[错误] Docker 未运行${NC}"
    echo "请先启动 Docker"
    exit 1
fi

echo -e "${GREEN}[✓] Docker 已安装并运行${NC}"
echo

# 切换到项目根目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}[警告] .env 文件不存在，从 .env.example 创建...${NC}"
    cp ".env.example" ".env"
    echo -e "${GREEN}[✓] 已创建 .env 文件${NC}"
    echo "[提示] 请编辑 .env 文件配置你的 API Key 等信息"
    echo
fi

# 检查 config.yaml 文件
if [ ! -f "config.yaml" ]; then
    echo -e "${YELLOW}[警告] config.yaml 文件不存在，从 config.example.yaml 创建...${NC}"
    cp "config.example.yaml" "config.yaml"
    echo -e "${GREEN}[✓] 已创建 config.yaml 文件${NC}"
    echo
fi

echo "============================================"
echo "  选择启动模式:"
echo "============================================"
echo
echo "  1) 基础模式 (前端 + 后端 + Nginx)"
echo "  2) 完整模式 (前端 + 后端 + Nginx + Sandbox)"
echo "  3) 开发模式 (前端 + 后端，不使用 Nginx)"
echo "  4) 停止所有服务"
echo "  5) 查看服务状态"
echo "  6) 查看日志"
echo
read -p "请选择 (1-6): " choice

case $choice in
    1)
        echo
        echo "[启动] 基础模式 - 前端 + 后端 + Nginx"
        docker compose -f docker/docker-compose-windows.yaml up -d --build
        ;;
    2)
        echo
        echo "[启动] 完整模式 - 前端 + 后端 + Nginx + Sandbox"
        docker compose -f docker/docker-compose-windows.yaml --profile with-sandbox up -d --build
        ;;
    3)
        echo
        echo "[启动] 开发模式 - 前端 + 后端 (不使用 Nginx)"
        docker compose -f docker/docker-compose-windows.yaml up -d frontend backend --build
        ;;
    4)
        echo
        echo "[停止] 停止所有 DeerFlow 服务..."
        docker compose -f docker/docker-compose-windows.yaml down
        echo -e "${GREEN}[✓] 所有服务已停止${NC}"
        exit 0
        ;;
    5)
        echo
        echo "[状态] DeerFlow 服务状态:"
        docker compose -f docker/docker-compose-windows.yaml ps
        exit 0
        ;;
    6)
        echo
        echo "[日志] DeerFlow 服务日志 (Ctrl+C 退出):"
        docker compose -f docker/docker-compose-windows.yaml logs -f
        exit 0
        ;;
    *)
        echo "无效选择"
        exit 1
        ;;
esac

echo
echo "============================================"
echo "  DeerFlow 已启动!"
echo "============================================"
echo
echo "  前端地址: http://localhost:3000"
echo "  后端 API: http://localhost:8000"
echo "  Nginx:   http://localhost:80"
echo
echo "  查看日志: docker compose -f docker/docker-compose-windows.yaml logs -f"
echo "  停止服务: docker compose -f docker/docker-compose-windows.yaml down"
echo