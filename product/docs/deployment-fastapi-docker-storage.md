---
type: report
author:
  - gpt
tags:
  - docker
  - web开发
  - deployment
  - file-storage
  - 端口映射
---
# Docker + FastAPI B/S 服务访问、持久化与大文件处理指南

本文面向已经理解计算机网络、软件工程和 AI 基础，但缺少项目级 Web 开发经验的读者。场景是：

- B/S 架构，前后端分离。
- 前端通过 RESTful API 调用后端。
- Server 端使用 Docker 部署。
- 后端框架是 FastAPI。
- 可能涉及 LoRA 微调数据、模型权重、训练产物、用户上传下载等大文件。
- 理解从个人实验到生产化的完整技术路径。

## 1. 先纠正几个关键误区

### 1.1 Docker 端口映射不等于互联网可访问

示例：

```bash
docker run -it --gpus all \
  -p 7860:7860/tcp \
  -p 8000:8000/tcp \
  hiyouga/llamafactory:latest \
  llamafactory-cli webui
```

这条命令做了两件事：

- 容器内的 `7860` 端口发布到宿主机的 `7860` 端口。
- 容器内的 `8000` 端口发布到宿主机的 `8000` 端口。

Docker 官方文档中，类似 `-p 8080:80` 的发布方式表示将宿主机端口转发到容器端口；未指定宿主机 IP 时，默认可能绑定到宿主机所有网络接口，例如 `0.0.0.0`。

但==这只解决“请求到达宿主机后，如何进入容器”的问题。它不解决这些问题==：

- 宿主机有没有公网 IP？
- 云厂商安全组是否放行端口？
- Linux 防火墙是否放行端口？
- 公司/学校/机房网络是否允许入站访问？
- 用户是否知道访问哪个域名或 IP？
- 是否有 HTTPS？
- 是否有登录鉴权？
- 是否允许把这个端口直接暴露给互联网？

所以，`-p 8000:8000` 不是公网发布方案，只是容器网络发布动作。

### 1.2 “内网服务”不一定需要公网 IP

如果用户通过 VPN 访问，那么业务服务本身可以没有公网 IP。常见做法是：

- VPN 网关有公网入口，或通过专线/零信任网络接入。
- 用户先连接 VPN。
- 浏览器访问内网 IP 或内网域名。
- 请求经过内网路由到服务器。
- 服务器上的反向代理把请求转发给 Docker 容器。

这比直接把 FastAPI 或 WebUI 暴露到公网更安全，也更适合私域产品。

### 1.3 容器内文件不是可靠持久化位置

容器文件系统适合放程序运行环境，不适合放重要业务数据。容器删除、重建、升级镜像后，容器内部新产生的数据可能丢失。

重要数据应该放在：

- 宿主机目录，通过 Bind Mount 挂入容器。
- Docker Named Volume。
- 数据库。
- 对象存储，例如 MinIO、S3、OSS、COS。
- NAS、分布式文件系统或专用模型仓库。

## 2. 三种部署层级

### 2.1 个人实验：云主机 + 端口开放

适合快速验证。

```mermaid
flowchart LR
  U[Browser] --> I[Public IP:8000]
  I --> H[Host Port 8000]
  H --> C[FastAPI Container:8000]
```

基本步骤：

1. 租一台有公网 IP 的云服务器。
2. 安装 Docker 和 NVIDIA Container Toolkit。
3. 运行容器并发布端口。
4. ==在云厂商安全组开放端口==，例如 `8000`、`7860`。
5. 在服务器防火墙放行对应端口。
6. 浏览器访问 `http://公网IP:8000`。

这种方式能跑通，但不推荐长期使用：

- 没有 HTTPS。
- 容易暴露调试接口。
- 缺少统一鉴权。
- 上传大文件容易把服务打挂。
- WebUI、API、文件目录容易被误暴露。

适合学习，不适合作为正式产品入口。

### 2.2 私域/VPN 小团队：推荐学习与初始落地方案

这是你当前场景最接近的方案。

```mermaid
flowchart LR
  U[User Browser] --> V[VPN Gateway]
  V --> D[Internal DNS / Internal IP]
  D --> R[Nginx or Caddy Reverse Proxy]
  R --> F[Frontend]
  R --> A[FastAPI API]
  A --> DB[(PostgreSQL)]
  A --> FS[(Mounted File Storage)]
  A --> Q[(Redis Queue)]
  Q --> W[GPU Worker]
  W --> FS
```

推荐特征：

- 服务不直接暴露公网。
- 用户必须先进入 VPN。
- ==对外只暴露 `80/443`，业务容器不直接给用户访问==。
- 使用 Nginx、Caddy 或 Traefik 做反向代理。
- ==FastAPI 容器只在 Docker 内部网络暴露==。
- 上传数据、模型、训练产物放在挂载目录或对象存储。
- 数据库只保存元数据和业务记录。

访问链路：

1. 用户连接 VPN。
2. 浏览器访问 `https://ai-service.internal.example.com`。
3. 内网 DNS 解析到服务器内网 IP。
4. Nginx/Caddy 接收请求。
5. `/` 转发到前端。
6. `/api` 转发到 FastAPI。
7. `/files` 不直接公开目录，而是经过鉴权或签名 URL 下载。

这个方案的工程复杂度适中，安全边界清晰，是私域产品的合理起点。

### 2.3 正式商业化：公网入口 + 完整平台能力

```mermaid
flowchart LR
  U[Browser] --> CDN[CDN / WAF]
  CDN --> LB[Load Balancer]
  LB --> RP[Reverse Proxy / Ingress]
  RP --> FE[Frontend Service]
  RP --> API[FastAPI API]
  API --> Auth[Auth Service]
  API --> DB[(PostgreSQL)]
  API --> Redis[(Redis)]
  API --> Obj[(S3 / MinIO Object Storage)]
  Redis --> Worker[GPU Worker Pool]
  Worker --> Obj
  API --> Mon[Logs / Metrics / Traces]
  Worker --> Mon
```

正式商业化通常需要：

- 域名、DNS、HTTPS 证书自动续期。
- WAF、限流、IP 黑白名单。
- 登录、权限、租户隔离。
- 数据库备份与恢复演练。
- 对象存储、生命周期规则、版本管理。
- 任务队列和 GPU Worker 池。
- 日志、指标、链路追踪。
- 资源配额、审计、账单或用量统计。
- 灰度发布和回滚。

如果只是一个实习或学习项目，不要一开始就上 Kubernetes。先把单机 Docker Compose 的边界做好，再逐步演进。

## 3. 推荐的单机私域架构

### 3.1 服务划分

最小可用但工程上比较健康的服务划分：

- `reverse-proxy`：Nginx/Caddy，负责 HTTPS、路由、上传大小限制、静态文件、代理转发。
- `frontend`：前端静态资源或前端服务。
- `api`：FastAPI，负责 RESTful API、鉴权、元数据、任务创建。
- `postgres`：关系型数据库，保存用户、任务、文件元数据。
- `redis`：缓存、任务队列、状态同步。
- `worker`：后台任务执行器，负责 LoRA 微调、模型转换、文件处理。
- `storage`：宿主机挂载目录、NAS，或 MinIO/S3。

### 3.2 为什么不要让 HTTP 请求直接跑训练

错误做法：

```text
POST /train
  -> FastAPI 接收请求
  -> 直接在请求处理函数里启动 LoRA 训练
  -> 等几十分钟或几小时
  -> 返回结果
```

这个设计在真实项目中很脆弱：

- HTTP 请求可能超时。
- 用户关闭浏览器后任务状态不清楚。
- API Worker 被长任务占满，其他请求无法响应。
- 失败重试困难。
- 日志、进度、取消任务都不好做。

正确做法：

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as FastAPI
  participant DB as PostgreSQL
  participant Q as Redis Queue
  participant W as GPU Worker
  participant S as File/Object Storage

  B->>A: POST /api/jobs
  A->>DB: Create job: queued
  A->>Q: Enqueue job_id
  A-->>B: 202 Accepted + job_id
  W->>Q: Fetch job
  W->>DB: Update running
  W->>S: Read dataset/model
  W->>S: Write LoRA output/logs
  W->>DB: Update succeeded/failed
  B->>A: GET /api/jobs/{job_id}
  A-->>B: status/progress/result metadata
```

==API 负责“接单和查状态”，Worker 负责“干重活”==。

## 4. Docker 挂载：Bind Mount 与 Named Volume

### 4.1 Bind Mount

Bind Mount 是把宿主机的具体目录挂进容器。

示例：

```bash
docker run \
  -v /srv/ai-app/uploads:/app/uploads \
  -v /srv/ai-app/models:/app/models \
  image:tag
```

优点：

- 目录位置清晰。
- 方便人工查看、备份、迁移。
- 适合模型、数据集、导出结果等大文件。

缺点：

- 宿主机路径依赖强。
- 权限、UID/GID、SELinux/AppArmor 需要处理。
- 多机部署时不能自然共享，除非背后是 NAS/NFS/分布式存储。

### 4.2 Named Volume

Named Volume 由 Docker 管理。

示例：

```yaml
services:
  postgres:
    image: postgres:16
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

优点：

- 生命周期由 Docker 管理。
- 适合数据库数据目录。
- Compose 使用方便。

缺点：

- 数据实际位置不如 Bind Mount 直观。
- 迁移、排查、备份时需要额外理解 Docker Volume。

### 4.3 推荐选择

| 数据类型            | 推荐位置                         |
| --------------- | ---------------------------- |
| PostgreSQL 数据目录 | Named Volume 或专用磁盘           |
| Redis 持久化       | Named Volume，或根据业务允许不持久化     |
| 用户上传原始文件        | Bind Mount、NAS、MinIO/S3      |
| LoRA 训练数据       | Bind Mount、NAS、MinIO/S3      |
| 模型权重            | Bind Mount、NAS、MinIO/S3、模型仓库 |
| 导出结果            | Bind Mount、MinIO/S3          |
| 日志              | 标准输出 + 日志采集，必要时挂载日志目录        |

## 5. 文件存储还是数据库

### 5.1 不要把大文件直接存进关系型数据库

关系型数据库适合保存结构化数据，例如：

- 用户 ID。
- 文件 ID。
- 原始文件名。
- 存储路径或对象 key。
- 文件大小。
- MIME 类型。
- 哈希值。
- 上传者。
- 创建时间。
- 权限信息。
- 任务状态。

不适合把几百 MB 到几十 GB 的模型文件、数据集、LoRA 权重直接作为 BLOB 存进去。

大文件进入数据库会带来：

- 备份体积暴涨。
- 查询和事务变慢。
- 数据库恢复困难。
- 应用和数据库耦合过重。
- 成本不可控。

### 5.2 推荐的元数据 + 文件本体分离

```mermaid
flowchart LR
  A[FastAPI] --> DB[(PostgreSQL: metadata)]
  A --> S[(File Storage: binary data)]

  DB --> M[file_id, owner_id, size, sha256, storage_key]
  S --> F[uploads/user-123/project-456/file.bin]
```

==数据库存“这是什么、谁的、在哪里、状态如何”。==  
==文件系统或对象存储存“真正的二进制内容”==。

## 6. FastAPI 上传下载设计

### 6.1 上传接口

FastAPI 官方文档推荐用 `UploadFile` 和 `File()` 处理 `multipart/form-data` 文件上传。

示意接口：

```python
from typing import Annotated

from fastapi import APIRouter, File, UploadFile

router = APIRouter()


@router.post("/files")
async def upload_file(file: Annotated[UploadFile, File()]):
    return {"filename": file.filename}
```

真实项目不能只保存 `file.filename`，需要做这些事：

- 校验用户身份。
- 校验用户是否有上传权限。
- 校验文件大小上限。
- 校验文件类型和扩展名。
- 不信任原始文件名，生成内部文件 ID。
- 分块写入磁盘，避免一次性读入内存。
- 计算哈希，便于去重、完整性校验和审计。
- 写数据库元数据。
- 上传失败时清理临时文件。

推荐上传流程：

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as FastAPI
  participant T as Temp Directory
  participant S as Final Storage
  participant DB as PostgreSQL

  B->>A: multipart upload
  A->>A: auth + size/type validation
  A->>T: stream chunks to temp file
  A->>A: compute sha256
  A->>S: atomic move to final path
  A->>DB: insert file metadata
  A-->>B: file_id
```

### 6.2 下载接口

FastAPI 官方文档中，`FileResponse` 可以直接返回文件，并处理 `Content-Length`、`Last-Modified`、`ETag` 等响应头。适合本地文件下载。

示意：

```python
from fastapi.responses import FileResponse


@router.get("/files/{file_id}/download")
async def download_file(file_id: str):
    path = resolve_file_path_after_auth(file_id)
    return FileResponse(
        path=path,
        filename="result.bin",
        media_type="application/octet-stream",
    )
```

大文件或动态生成内容可以用 `StreamingResponse` 分块返回，避免一次性加载到内存。

更生产化的做法：

- FastAPI 先鉴权。
- 鉴权通过后返回短期有效的签名 URL。
- 浏览器直接从 Nginx、MinIO、S3 或 CDN 下载。
- FastAPI 不承担大文件传输流量。

### 6.3 不要直接公开整个上传目录

危险做法：

```python
app.mount("/uploads", StaticFiles(directory="/app/uploads"), name="uploads")
```

如果 `/app/uploads` 里混有不同用户文件，这会造成严重越权风险。

`StaticFiles` 适合公开的 CSS、JS、图片等静态资源，不适合直接公开用户私有上传目录。用户文件下载应经过鉴权，或者使用带过期时间的签名 URL。

## 7. 大文件、LoRA 与模型管理

### 7.1 大文件上传

大文件需要考虑：

- 反向代理上传大小限制，例如 Nginx `client_max_body_size`。
- FastAPI/ASGI Server 超时。
- 浏览器上传超时和进度条。
- 磁盘空间不足。
- 临时文件清理。
- 断点续传。
- 并发上传限流。

学习阶段可以先做普通表单上传。  
一旦文件超过几百 MB，建议考虑分片上传。

分片上传模型：

```mermaid
sequenceDiagram
  participant B as Browser
  participant A as FastAPI
  participant S as Storage
  participant DB as DB

  B->>A: POST /uploads/init
  A-->>B: upload_id
  loop chunks
    B->>A: PUT /uploads/{upload_id}/parts/{part_no}
    A->>S: save part
  end
  B->>A: POST /uploads/{upload_id}/complete
  A->>S: merge or compose parts
  A->>DB: create file record
  A-->>B: file_id
```

### 7.2 模型文件管理

模型和 LoRA 权重不是普通附件。它们通常很大，并且会被训练、推理、评估流程复用。

建议单独建模：

- `models`：基础模型。
- `datasets`：训练数据集。
- `adapters`：LoRA/adapter 权重。
- `jobs`：训练或推理任务。
- `artifacts`：任务产物。

每个对象都应该有：

- 唯一 ID。
- 所属用户或项目。
- 存储位置。
- 大小。
- 哈希。
- 创建时间。
- 版本或来源。
- 可见性。
- 生命周期状态。

### 7.3 训练任务目录结构

如果使用宿主机 Bind Mount，可以这样组织：

```text
/srv/ai-app/
  uploads/
    user-001/
      project-001/
  datasets/
    dataset-001/
  models/
    base/
    adapters/
  jobs/
    job-20260507-0001/
      input/
      output/
      logs/
      checkpoints/
  tmp/
```

注意：

- 不要让用户提供的文件名直接决定最终路径。
- 不要让多个任务随意写同一个目录。
- 任务目录要能被清理、备份、审计。

## 8. 性能优化路径

### 8.1 第一阶段：单机够用

适合学习和私域小团队早期。

- Docker Compose 部署。
- Nginx/Caddy 做反向代理。
- PostgreSQL 存元数据。
- 宿主机目录存大文件。
- Redis + Worker 跑后台任务。

### 8.2 第二阶段：把大文件流量移出 API

当下载、上传文件很大时：

- 上传改为前端直传对象存储，FastAPI 签发上传凭证。
- 下载改为签名 URL。
- Nginx 或对象存储承担文件传输。
- FastAPI 只做权限、元数据和任务编排。

### 8.3 第三阶段：多机和 GPU 调度

当单机 GPU 不够时：

- Worker 多实例。
- 队列按任务类型、模型类型、GPU 显存需求分流。
- 使用共享对象存储。
- 考虑 Kubernetes、Slurm、Ray 或专用调度系统。

不要过早进入这一阶段。没有清晰的任务模型、文件模型和权限模型，上 Kubernetes 只会把混乱放大。

## 9. 安全边界

### 9.1 必须做的安全措施

- 所有 API 都要有鉴权。
- 用户只能访问自己的文件和任务。
- 文件名必须规范化，内部使用 UUID 或雪花 ID。
- 禁止路径穿越，例如 `../../etc/passwd`。
- 限制上传大小和类型。
- 上传目录不要直接公开。
- 生产环境关闭或保护 Swagger/OpenAPI 文档。
- 反向代理设置请求体大小、超时、限流。
- 日志不要打印密钥、token、隐私数据。
- 定期备份数据库和重要文件。

### 9.2 常见错误清单

以下做法在工程上不可接受：

- 把 FastAPI 调试服务直接裸露公网。
- 把 LLaMA Factory WebUI 无鉴权暴露给公网。
- 把用户上传目录直接挂到 `/static`。
- 把训练任务写在 HTTP 请求函数里同步执行。
- 把几十 GB 模型文件存进关系型数据库。
- 没有用户隔离，所有人的文件混在一个目录。
- 只备份数据库，不备份文件存储。
- 只备份文件，不备份数据库元数据。
- 没有磁盘空间监控。
- 没有任务失败状态和日志。

## 10. 推荐 Docker Compose 形态

下面是结构示意，不是可直接复制上线的完整配置。

```yaml
services:
  reverse-proxy:
    image: caddy:2
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - api
      - frontend

  frontend:
    image: your-frontend:latest

  api:
    image: your-fastapi:latest
    environment:
      DATABASE_URL: postgresql://app:password@postgres:5432/app
      REDIS_URL: redis://redis:6379/0
      STORAGE_ROOT: /data
    volumes:
      - /srv/ai-app/data:/data
    depends_on:
      - postgres
      - redis

  worker:
    image: your-worker:latest
    environment:
      DATABASE_URL: postgresql://app:password@postgres:5432/app
      REDIS_URL: redis://redis:6379/0
      STORAGE_ROOT: /data
    volumes:
      - /srv/ai-app/data:/data
    deploy:
      resources:
        reservations:
          devices:
            - capabilities: ["gpu"]
    depends_on:
      - postgres
      - redis

  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: app
      POSTGRES_USER: app
      POSTGRES_PASSWORD: password
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7

volumes:
  pgdata:
```

关键点：

- 只把反向代理端口暴露给用户。
- `api`、`worker`、`postgres`、`redis` 默认只在 Docker 内部网络通信。
- 大文件目录通过 `/srv/ai-app/data:/data` 挂载。
- 数据库数据使用 Named Volume。
- 真实项目不要把密码写死在 Compose 文件中，应使用 `.env`、密钥管理或部署平台的 secret 机制。

## 11. 面向新手的提问框架

当你以后设计类似系统时，不要只问“Docker 怎么暴露端口”。更好的问题是：

### 11.1 访问入口

- 用户从哪里访问：公网、内网、VPN、零信任网络？
- 服务是否必须有公网 IP？
- 是否有域名？
- 是否必须 HTTPS？
- 谁负责 TLS 证书？
- 是否允许直接暴露业务容器端口？

### 11.2 用户和权限

- 是否多用户？
- 用户之间的数据是否隔离？
- 管理员能否查看所有任务？
- 文件下载是否需要鉴权？
- 链接是否可以分享？有效期多久？

### 11.3 数据与文件

- 哪些是结构化数据？
- 哪些是大文件？
- 文件最大多大？
- 文件保留多久？
- 是否需要备份？
- 是否需要版本管理？
- 是否允许重复上传？

### 11.4 任务执行

- 哪些操作是秒级请求？
- 哪些操作是分钟级或小时级任务？
- 任务能否取消？
- 任务失败如何展示？
- 是否需要进度条？
- GPU 资源如何排队？

### 11.5 运维

- 如何查看日志？
- 如何监控磁盘、GPU、内存？
- 如何升级镜像？
- 如何回滚？
- 如何恢复备份？
- 如何限制单个用户资源用量？

## 12. 可行性评估

### 12.1 个人实验

可行性：高。  
成本：低。  
风险：高。

适合：

- 快速验证模型或 WebUI。
- 学习 Docker 端口映射。
- 本地或临时云服务器测试。

不适合：

- 多用户。
- 存放敏感数据。
- 长期运行。
- 直接对公网开放。

### 12.2 私域/VPN 小团队

可行性：高。  
成本：中。  
风险：可控。

这是当前场景的推荐方案。

建议路线：

1. 单机 Docker Compose。
2. VPN 访问。
3. Nginx/Caddy 作为唯一入口。
4. FastAPI 做 API 和鉴权。
5. PostgreSQL 存元数据。
6. 宿主机挂载目录存文件。
7. Redis + Worker 跑训练任务。
8. 后续引入 MinIO/S3。

### 12.3 正式商业化

可行性：中到高，取决于团队能力。  
成本：高。  
风险：需要系统性治理。

需要补齐：

- 多租户权限模型。
- 对象存储。
- 审计日志。
- 限流和配额。
- 监控告警。
- 备份恢复演练。
- 安全扫描。
- 自动化部署。
- GPU 调度。

不要从商业化架构开始学习。正确路径是先把私域单机版做扎实，再逐步替换瓶颈部件。

## 13. 最小推荐落地路线

第一步，跑通私域访问：

- 服务器加入 VPN 网络。
- 用户通过 VPN 访问服务器内网 IP。
- Nginx/Caddy 暴露 `443`。
- 容器 API 不直接暴露给用户。

第二步，跑通数据持久化：

- PostgreSQL 保存元数据。
- `/srv/ai-app/data` 保存上传文件和训练产物。
- Compose 中使用 Bind Mount 和 Named Volume。

第三步，跑通任务模型：

- API 创建任务并返回 `job_id`。
- Worker 消费任务。
- 前端轮询任务状态。
- 任务成功后生成可下载结果。

第四步，优化大文件：

- 上传限制、分块、进度。
- 下载使用 Nginx、MinIO 或签名 URL。
- 加入文件生命周期清理。

第五步，补齐运维：

- 日志。
- 监控。
- 备份。
- 权限。
- 安全检查。

## 14. 验收清单

一个相对健康的私域版本至少应该满足：

- VPN 外用户无法访问服务。
- VPN 内用户可以通过域名或内网 IP 访问。
- 只有反向代理端口对用户开放。
- 容器重建后，数据库和上传文件仍存在。
- 用户只能看到和下载自己的文件。
- 大文件上传不会让 API 进程内存暴涨。
- 长时间 LoRA 训练不会阻塞普通 API 请求。
- 任务有 `queued`、`running`、`succeeded`、`failed` 等状态。
- 失败任务能看到错误摘要或日志位置。
- 临时文件和过期产物会被清理。
- 数据库和重要文件有备份策略。
- 磁盘空间、GPU、内存有监控或至少有人工检查脚本。

## 15. 一句话结论

公网访问不是 Docker 端口映射本身解决的，而是由网络入口、路由、防火墙、反向代理、域名、TLS 和鉴权共同解决的。数据持久化也不应该依赖容器内部文件系统，而应把结构化元数据放数据库，把大文件放挂载目录、NAS 或对象存储。对涉及 LoRA、模型和大文件的系统，FastAPI 应该负责 API、鉴权和任务编排，真正耗时耗资源的训练与文件传输应交给 Worker、反向代理或对象存储。
