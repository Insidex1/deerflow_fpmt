# Docker 镜像仓库修复指南

## 问题原因

Docker Desktop 配置了不可用的镜像仓库 `docker.mirrors.aliyuncs.com`，
导致所有 Docker 镜像拉取失败，错误信息：

```
dial tcp: lookup docker.mirrors.aliyuncs.com: no such host
```

## 修复步骤

### 方法一：手动修复（推荐）

1. **关闭 Docker Desktop**
   - 右键任务栏 Docker 图标 → "Quit Docker Desktop"

2. **修改配置文件**
   - 打开文件：`%USERPROFILE%\.docker\daemon.json`
   - 删除或注释掉 `"registry-mirrors"` 配置
   - 或者用以下内容替换整个文件：

```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false
}
```

3. **重新启动 Docker Desktop**

4. **测试**
   ```cmd
   docker pull hello-world:latest
   ```

### 方法二：使用脚本修复

以管理员身份运行 `docker/fix-docker-mirror.bat`

## 修复后启动 DeerFlow

```cmd
cd /d E:\DeerFlow
docker compose -f docker/docker-compose-dev.yaml up -d --build
```

首次构建需要 5-10 分钟。