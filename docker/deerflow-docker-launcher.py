#!/usr/bin/env python3
"""
DeerFlow Docker Launcher
"""

import os
import sys
import subprocess
import threading
import time
import ctypes
import msvcrt

# When PyInstaller extracts to temp, __file__ may not exist.
# Use sys.executable to find the real project root.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DOCKER_DIR = os.path.join(PROJECT_ROOT, "docker")


def get_compose_file():
    return os.path.join(DOCKER_DIR, "docker-compose-dev.yaml")


def msg_box(title, text, style=0):
    """Show a Windows message box. Returns button ID."""
    return ctypes.windll.user32.MessageBoxW(0, text, title, style)


def check_docker():
    try:
        r = subprocess.run(["docker", "--version"], capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            return False, "Docker not installed"
        r = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=10)
        if r.returncode != 0:
            return False, "Docker not running. Please start Docker Desktop."
        return True, "Docker is ready"
    except FileNotFoundError:
        return False, "Docker not installed"
    except Exception as e:
        return False, f"Docker check error: {e}"


def docker_compose(action, env_extra=None):
    compose_path = get_compose_file()
    if not os.path.exists(compose_path):
        return False, f"Compose file not found: {compose_path}"

    cmd = ["docker", "compose", "-f", compose_path, action]
    if action == "up":
        cmd = ["docker", "compose", "-f", compose_path, "up", "-d", "--build"]
    elif action == "down":
        cmd = ["docker", "compose", "-f", compose_path, "down"]
    elif action == "ps":
        cmd = ["docker", "compose", "-f", compose_path, "ps"]
    elif action == "logs":
        cmd = ["docker", "compose", "-f", compose_path, "logs", "--tail", "50"]
    elif action == "restart":
        cmd = ["docker", "compose", "-f", compose_path, "restart"]

    env = os.environ.copy()
    env["DEER_FLOW_ROOT"] = PROJECT_ROOT
    if env_extra:
        env.update(env_extra)

    try:
        if action == "up":
            # Stream output in real-time
            proc = subprocess.Popen(
                cmd, cwd=PROJECT_ROOT,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, env=env,
                encoding='utf-8', errors='replace'
            )
            lines = []
            for line in proc.stdout:
                line = line.strip()
                if line:
                    lines.append(line)
                    print(f"  {line}")
            proc.wait()
            return proc.returncode == 0, "\n".join(lines)
        else:
            r = subprocess.run(cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=120, env=env)
            if r.returncode == 0:
                return True, r.stdout
            else:
                return False, r.stderr
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)


def do_check():
    ok, msg = check_docker()
    if ok:
        msg_box("Docker Status", f"Docker is ready.\n\nCompose file:\n{get_compose_file()}", 0x40)
    else:
        msg_box("Docker Status", f"{msg}\n\nPlease install/start Docker Desktop.", 0x10)
    return ok


def do_up():
    # Step 1: Check Docker
    print("[1/5] Checking Docker...")
    ok, msg = check_docker()
    if not ok:
        msg_box("Error", f"{msg}\n\nPlease install and start Docker Desktop.", 0x10)
        return False
    print(f"  OK: {msg}")

    # Step 2: Clean old
    print("[2/5] Cleaning old containers...")
    ok, out = docker_compose("down")
    print("  Done")

    # Step 3: Build
    print("[3/5] Building Docker images (5-10 minutes first time)...")
    print("  Building... please wait...")
    ok, out = docker_compose("up")
    if not ok:
        msg_box("Build Failed", f"Build failed:\n\n{out[:2000]}", 0x10)
        return False
    print("  Build complete")

    # Step 4: Check status
    print("[4/5] Checking container status...")
    ok, out = docker_compose("ps")
    print(out)

    # Step 5: Done
    print("[5/5] Done!")
    print()
    print("URLs:")
    print("  Frontend:    http://localhost:3000")
    print("  API Docs:    http://localhost:8001/docs")
    print("  Nginx Proxy: http://localhost:2026")

    # Ask to open browser
    result = msg_box(
        "DeerFlow Started",
        "DeerFlow started successfully!\n\n"
        "Frontend:    http://localhost:3000\n"
        "API Docs:    http://localhost:8001/docs\n"
        "Nginx Proxy: http://localhost:2026\n\n"
        "Open frontend in browser?",
        0x24  # MB_YESNO | MB_ICONQUESTION
    )
    if result == 6:  # IDYES
        import webbrowser
        webbrowser.open("http://localhost:3000")

    return True


def do_down():
    print("Stopping DeerFlow services...")
    ok, out = docker_compose("down")
    if ok:
        msg_box("Stopped", "DeerFlow services stopped.", 0x40)
    else:
        msg_box("Error", f"Stop failed:\n{out[:1000]}", 0x10)


def do_status():
    ok, out = docker_compose("ps")
    if ok:
        msg_box("Service Status", out if out.strip() else "No services running.", 0x40)
    else:
        msg_box("Error", f"Cannot get status:\n{out[:1000]}", 0x10)


def do_logs():
    print("=== DeerFlow Logs (Ctrl+C to exit) ===")
    compose_path = get_compose_file()
    env = os.environ.copy()
    env["DEER_FLOW_ROOT"] = PROJECT_ROOT
    try:
        subprocess.run(
            ["docker", "compose", "-f", compose_path, "logs", "-f", "--tail", "50"],
            cwd=PROJECT_ROOT, env=env
        )
    except KeyboardInterrupt:
        pass


def interactive_menu():
    """Interactive menu for double-click launch."""
    while True:
        ok, msg = check_docker()
        docker_status = msg

        result = msg_box(
            "DeerFlow Docker Launcher",
            f"Docker Status: {docker_status}\n\n"
            f"Project: {PROJECT_ROOT}\n\n"
            "Click:\n"
            "  [Yes]  Start Services\n"
            "  [No]   Stop Services\n"
            "  [Cancel] Exit",
            0x23  # MB_YESNOCANCEL | MB_ICONQUESTION
        )

        if result == 6:  # IDYES - Start
            if not ok:
                msg_box("Error", "Docker is not ready. Please start Docker Desktop first.", 0x10)
                continue
            do_up()
        elif result == 7:  # IDNO - Stop
            do_down()
        else:  # IDCANCEL or close
            break


def main():
    if len(sys.argv) > 1:
        action = sys.argv[1].lower()
        if action == "check":
            do_check()
        elif action == "up":
            do_up()
        elif action == "down":
            do_down()
        elif action == "status":
            do_status()
        elif action == "logs":
            do_logs()
        else:
            print(f"Unknown action: {action}")
            print("Usage: DeerFlow.exe [check|up|down|status|logs]")
    else:
        # Interactive mode (double-click)
        interactive_menu()


if __name__ == "__main__":
    main()