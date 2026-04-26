#!/usr/bin/env python3
"""
DeerFlow 一键启动器 v7.0
- 检查 .venv 是否已安装依赖, 已安装则跳过 uv sync
- 如果依赖未安装, 才执行 uv sync (仅首次需要)
"""

import os
import sys
import time
import socket
import subprocess
import webbrowser
from pathlib import Path
from datetime import datetime

# ============================================================
# 路径定位
# ============================================================
if getattr(sys, 'frozen', False):
    SCRIPT_DIR = Path(sys.executable).resolve().parent
    DEERFLOW_DIR = SCRIPT_DIR.parent
else:
    SCRIPT_DIR = Path(__file__).resolve().parent
    DEERFLOW_DIR = SCRIPT_DIR.parent

BACKEND_DIR = DEERFLOW_DIR / "backend"
FRONTEND_DIR = DEERFLOW_DIR / "frontend"
LOG_DIR = DEERFLOW_DIR / "logs"
VENV_DIR = BACKEND_DIR / ".venv"
VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"

BACKEND_PORT = 8001
FRONTEND_PORT = 3000

# ============================================================
# 日志
# ============================================================
LOG_DIR.mkdir(exist_ok=True)
log_file = LOG_DIR / f"startup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"


def log(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {msg}"
    try:
        print(line)
    except UnicodeEncodeError:
        safe = line.encode('ascii', errors='replace').decode('ascii')
        print(safe)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def check_port(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def wait_for_port(port, timeout=120, label=""):
    start = time.time()
    while time.time() - start < timeout:
        if check_port(port):
            log(f"  [OK] {label} 已就绪 (端口 {port})")
            return True
        time.sleep(2)
    log(f"  [!!] {label} 启动超时 (端口 {port})")
    return False


def kill_process_on_port(port):
    try:
        result = subprocess.run(
            f'netstat -ano | findstr ":{port} "',
            shell=True, capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.strip().split("\n"):
            parts = line.strip().split()
            if len(parts) >= 5 and "LISTENING" in line:
                pid = parts[-1]
                subprocess.run(f"taskkill /F /PID {pid}", shell=True,
                               capture_output=True, timeout=5)
                log(f"  [..] 已释放端口 {port} (PID {pid})")
    except Exception:
        pass


def check_deps_installed():
    """检查 .venv 是否已安装 langgraph (核心依赖)"""
    if not VENV_PYTHON.exists():
        return False
    result = subprocess.run(
        [str(VENV_PYTHON), "-c", "import langgraph; print('ok')"],
        capture_output=True, text=True, timeout=10
    )
    return result.returncode == 0


def ensure_env_file():
    """确保 .env 文件存在, 设置必要的环境变量占位值"""
    env_path = DEERFLOW_DIR / ".env"
    if env_path.exists():
        log("  [OK] .env 文件已存在")
    else:
        log("  [*] 创建 .env 文件 (设置环境变量占位值)...")
        env_content = """# DeerFlow 环境变量配置
# 由启动器自动生成 - 请根据你的实际情况修改 API Key

# OpenAI API Key (必填, 否则 gpt-4 模型无法使用)
# 如果你没有 OpenAI Key, 请注释掉 config.yaml 中的 gpt-4 模型配置
OPENAI_API_KEY=sk-placeholder

# 可选: 其他模型 API Key (按需配置)
# DEEPSEEK_API_KEY=your-deepseek-api-key
# GEMINI_API_KEY=your-gemini-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
"""
        env_path.write_text(env_content, encoding="utf-8")
        log("  [OK] .env 文件已创建")

    # 确保 frontend/.env 存在, 设置后端连接地址
    # 在没有 nginx 的开发模式下, 前端需要直接连接后端 gateway
    frontend_env_path = FRONTEND_DIR / ".env"
    if not frontend_env_path.exists():
        log("  [*] 创建 frontend/.env 文件 (设置后端连接地址)...")
        frontend_env_content = f"""# DeerFlow Frontend Environment Configuration
# 由启动器自动生成 - 直接连接后端 gateway (无 nginx 模式)

# Backend API base URL - points directly to the gateway
NEXT_PUBLIC_BACKEND_BASE_URL=http://localhost:{BACKEND_PORT}

# LangGraph API base URL - use gateway-compatible endpoint (must include /api prefix for SDK compatibility)
NEXT_PUBLIC_LANGGRAPH_BASE_URL=http://localhost:{BACKEND_PORT}/api
"""
        frontend_env_path.write_text(frontend_env_content, encoding="utf-8")
        log(f"  [OK] frontend/.env 已创建 (后端地址: http://localhost:{BACKEND_PORT})")
    else:
        log("  [OK] frontend/.env 文件已存在")
        # 检查 frontend/.env 中的端口和 /api 后缀是否正确
        current_content = frontend_env_path.read_text(encoding="utf-8")
        expected_backend_url = f"http://localhost:{BACKEND_PORT}"
        expected_langgraph_url = f"http://localhost:{BACKEND_PORT}/api"
        needs_update = False
        if expected_backend_url not in current_content:
            needs_update = True
            log(f"  [..] frontend/.env 后端端口需要更新为 {BACKEND_PORT}")
        if expected_langgraph_url not in current_content:
            needs_update = True
            log(f"  [..] frontend/.env LangGraph URL 需要添加 /api 后缀")
        if needs_update:
            log(f"  [*] 更新 frontend/.env ...")
            frontend_env_content = f"""# DeerFlow Frontend Environment Configuration
# 由启动器自动生成 - 直接连接后端 gateway (无 nginx 模式)

# Backend API base URL - points directly to the gateway
NEXT_PUBLIC_BACKEND_BASE_URL=http://localhost:{BACKEND_PORT}

# LangGraph API base URL - use gateway-compatible endpoint (must include /api prefix for SDK compatibility)
NEXT_PUBLIC_LANGGRAPH_BASE_URL=http://localhost:{BACKEND_PORT}/api
"""
            frontend_env_path.write_text(frontend_env_content, encoding="utf-8")
            log(f"  [OK] frontend/.env 已更新 (后端地址: http://localhost:{BACKEND_PORT})")


# ============================================================
# 启动后端 (Gateway API)
# ============================================================
def start_backend():
    log("")
    log("=" * 50)
    log("  [1/2] 启动后端服务 (Gateway)...")
    log("=" * 50)

    kill_process_on_port(BACKEND_PORT)

    if not BACKEND_DIR.exists():
        log(f"  [!!] 后端目录不存在: {BACKEND_DIR}")
        return False

    # 确保 .env 文件存在
    ensure_env_file()

    # 检查依赖是否已安装
    if check_deps_installed():
        log("  [OK] 后端依赖已安装, 跳过 uv sync")
    else:
        log("  安装后端依赖 (uv sync, 仅首次需要, 约1-2分钟)...")
        log("  [*] 使用清华镜像源加速下载")
        env = os.environ.copy()
        env["UV_INDEX_URL"] = "https://pypi.tuna.tsinghua.edu.cn/simple"
        result = subprocess.run(
            "uv sync",
            cwd=str(BACKEND_DIR), shell=True, capture_output=True, text=True,
            timeout=600, env=env
        )
        if result.returncode != 0:
            log(f"  [!!] uv sync 失败: {result.stderr.strip()[:300]}")
            return False
        log("  [OK] 依赖安装完成 (194 packages)")

    # 启动 uvicorn (用 .venv 的 python)
    # 注意: 不使用 --reload 模式, 因为 WatchFiles 会检测到 .venv 中大量临时文件变化导致不断重启
    # 同时排除 .venv 目录避免路径污染
    backend_log = LOG_DIR / "backend.log"
    cmd = f'"{VENV_PYTHON}" -m uvicorn app.gateway.app:app --host 0.0.0.0 --port {BACKEND_PORT}'
    log(f"  [*] cd {BACKEND_DIR}")
    log(f"  [*] {cmd}")

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(BACKEND_DIR),
            shell=True,
            stdout=open(backend_log, "a", encoding="utf-8"),
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        log(f"  [*] 后端进程已启动 (PID: {proc.pid})")
    except Exception as e:
        log(f"  [!!] 启动失败: {e}")
        return False

    # 等待就绪
    if wait_for_port(BACKEND_PORT, 60, "后端"):
        return True

    # 超时了, 看看日志
    try:
        with open(backend_log, "r", encoding="utf-8") as f:
            lines = f.readlines()
            if lines:
                log(f"  [*] 后端日志最后10行:")
                for line in lines[-10:]:
                    log(f"       {line.strip()}")
    except Exception:
        pass

    return False



# ============================================================
# 启动前端
# ============================================================
def start_frontend():
    log("")
    log("=" * 50)
    log("  [2/2] 启动前端服务...")
    log("=" * 50)

    kill_process_on_port(FRONTEND_PORT)

    # 检查 node_modules
    if not (DEERFLOW_DIR / "node_modules").exists():
        log("  安装前端依赖 (首次启动, 可能需要几分钟)...")
        result = subprocess.run(
            "pnpm install --no-frozen-lockfile",
            cwd=str(DEERFLOW_DIR), shell=True, capture_output=True, text=True,
            timeout=300
        )
        if result.returncode != 0:
            log(f"  [!!] 依赖安装失败: {result.stderr.strip()[:200]}")
            return False
        log("  [OK] 依赖安装完成")

    # 启动前端
    frontend_log = LOG_DIR / "frontend.log"
    cmd = "pnpm --filter deer-flow-frontend dev"
    log(f"  [*] cd {DEERFLOW_DIR}")
    log(f"  [*] {cmd}")

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(DEERFLOW_DIR),
            shell=True,
            stdout=open(frontend_log, "a", encoding="utf-8"),
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        log(f"  [*] 前端进程已启动 (PID: {proc.pid})")
    except Exception as e:
        log(f"  [!!] 启动失败: {e}")
        return False

    # 等待就绪
    if wait_for_port(FRONTEND_PORT, 120, "前端"):
        return True

    # 超时了, 看看日志
    try:
        with open(frontend_log, "r", encoding="utf-8") as f:
            lines = f.readlines()
            if lines:
                log(f"  [*] 前端日志最后10行:")
                for line in lines[-10:]:
                    log(f"       {line.strip()}")
    except Exception:
        pass

    return False


# ============================================================
# 主函数
# ============================================================
def main():
    print()
    print("  +------------------------------------------+")
    print("  |        DeerFlow 一键启动器 v7.0          |")
    print("  +------------------------------------------+")
    print(f"  工作目录: {DEERFLOW_DIR}")
    print(f"  日志文件: {log_file}")
    print()

    # 验证目录
    if not BACKEND_DIR.exists():
        print(f"  [!!] 错误: 未找到后端目录 {BACKEND_DIR}")
        input("按 Enter 键退出...")
        return 1
    if not FRONTEND_DIR.exists():
        print(f"  [!!] 错误: 未找到前端目录 {FRONTEND_DIR}")
        input("按 Enter 键退出...")
        return 1

    log("DeerFlow 启动中...")

    # 启动后端
    backend_ok = start_backend()

    # 启动前端
    frontend_ok = start_frontend()

    # 结果
    log("")
    log("=" * 50)
    log("  启动结果")
    log("=" * 50)
    log(f"  后端: {'[OK] 已启动' if backend_ok else '[!!] 失败'}")
    log(f"  前端: {'[OK] 已启动' if frontend_ok else '[!!] 失败'}")

    if backend_ok or frontend_ok:
        log("")
        log("  访问地址:")
        if frontend_ok:
            log(f"     前端: http://localhost:{FRONTEND_PORT}")
        if backend_ok:
            log(f"     后端: http://localhost:{BACKEND_PORT}/docs")
        log("")
        log("  提示: 按 Ctrl+C 停止所有服务")
        log("")

        # 自动打开浏览器
        if frontend_ok:
            try:
                webbrowser.open(f"http://localhost:{FRONTEND_PORT}")
            except Exception:
                pass

        # 保持运行
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            log("")
            log("正在停止服务...")
            kill_process_on_port(BACKEND_PORT)
            kill_process_on_port(FRONTEND_PORT)
            log("[OK] 已停止所有服务")
    else:
        log("")
        log("[!!] 启动失败, 请检查日志文件:")
        log(f"   {log_file}")
        log("")
        input("按 Enter 键退出...")

    return 0


if __name__ == "__main__":
    sys.exit(main())
