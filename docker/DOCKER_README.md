# DeerFlow Docker 启动指南

## 前置要求

1. **安装 Docker Desktop**
   - Windows: https://www.docker.com/products/docker-desktop
   - 确保 Docker Desktop 正在运行

2. **配置环境变量**
   - 确保项目根目录有 `.env` 文件（从 `.env.example` 复制）
   - 确保项目根目录有 `config.yaml` 文件（从 `config.example.yaml` 复制）
   - 在 `.env` 中配置你的 API Key 等信息

## 启动方式

### 方式一：使用启动脚本（推荐）

**Windows:**
```cmd
docker\start-docker.bat
```

**Linux/Mac:**
```bash
chmod +x docker/start-docker.sh
./docker/start-docker.sh
```

### 方式二：直接使用 Docker Compose

**基础模式（前端 + 后端 + Nginx）:**
```cmd
docker compose -f docker/docker-compose-windows.yaml up -d --build
```

**完整模式（包含 Sandbox）:**
```cmd
docker compose -f docker/docker-compose-windows.yaml --profile with-sandbox up -d --build
```

**开发模式（不含 Nginx）:**
```cmd
docker compose -f docker/docker-compose-windows.yaml up -d frontend backend --build
```

## 访问地址

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:3000 |
| 后端 API | http://localhost:8000 |
| Nginx 代理 | http://localhost:80 |
| API 文档 | http://localhost:8000/docs |

## 常用命令

```cmd
# 查看服务状态
docker compose -f docker/docker-compose-windows.yaml ps

# 查看日志
docker compose -f docker/docker-compose-windows.yaml logs -f

# 查看特定服务日志
docker compose -f docker/docker-compose-windows.yaml logs -f backend

# 停止服务
docker compose -f docker/docker-compose-windows.yaml down

# 重启服务
docker compose -f docker/docker-compose-windows.yaml restart

# 重新构建并启动
docker compose -f docker/docker-compose-windows.yaml up -d --build
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `docker/docker-compose-windows.yaml` | Windows 兼容的 Docker Compose 配置 |
| `docker/start-docker.bat` | Windows 启动脚本 |
| `docker/start-docker.sh` | Linux/Mac 启动脚本 |
| `backend/Dockerfile` | 后端镜像构建文件 |
| `frontend/Dockerfile` | 前端镜像构建文件 |
| `docker/nginx/nginx.conf` | Nginx 反向代理配置 |

## 与桌面启动器的区别

| 特性 | 桌面启动器 | Docker 启动 |
|------|-----------|-------------|
| 代码位置 | 本地文件系统 | 本地文件系统（通过 volumes 挂载） |
| 依赖安装 | 本地安装 | 容器内安装 |
| 热重载 | 支持 | 支持（通过 volumes 挂载） |
| 隔离性 | 低 | 高 |
| 启动速度 | 快 | 较慢（需要构建镜像） |
| 端口冲突 | 可能 | 不会（容器隔离） |

## 故障排除

### 1. 端口被占用
如果端口被占用，可以在 `.env` 文件中修改端口映射：
```env
NGINX_PORT=8080
FRONTEND_PORT=3001
BACKEND_PORT=8001
```

### 2. 容器无法启动
查看日志排查问题：
```cmd
docker compose -f docker/docker-compose-windows.yaml logs
```

### 3. 依赖安装失败
重新构建镜像：
```cmd
docker compose -f docker/docker-compose-windows.yaml build --no-cache
```

### 4. 前端无法连接后端
检查 `NEXT_PUBLIC_API_URL` 环境变量是否正确设置。

### 5. 后端找不到 skills 目录
确保 `docker-compose-windows.yaml` 中正确挂载了 skills 目录：
```yaml
volumes:
  - ../skills:/app/skills