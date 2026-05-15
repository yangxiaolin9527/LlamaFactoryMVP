# LLaMAFactory 前后端分离 MVP：仓库方案评估与 Codex 启动说明

本文用于供新的 Codex 会话快速理解背景、环境、仓库组织和第一阶段目标。

## 1. 背景

目标是在 LLaMAFactory 开源代码基础上做一个本地 MVP，验证“**去 Gradio、前后端分离**、FastAPI 编排训练任务”的产品化路径。

原 LLaMAFactory 面向科研和实验用户，已有 CLI、WebUI、Docker、训练 YAML 示例等能力。MVP 不应改动其训练核心，而应新增一个受控的产品化编排层：

- 前端页面收集训练参数。
- FastAPI 定义协议数据结构和 OpenAPI 文档。
- 后端根据请求生成 LLaMAFactory YAML。
- 后端用子进程调用 `llamafactory-cli train <generated.yaml>`。
- 后端追踪进程、读取 相关信息 和 stdout/stderr 日志。
- 前端短轮询展示状态、loss、epoch、step，并下载结果文件。

第一阶段只跑通一条 LoRA SFT 闭环，不做完整平台化。

## 2. 当前运行环境事实

- 主机是 Windows 11。
- 推荐开发环境是 WSL2，不是 Windows 文件系统。
- 项目文件应放在 WSL Linux 文件系统中，例如 `~/projects/...`，不要放在 `/mnt/c/...`。
- Docker Desktop WSL2 集成已在用户普通 WSL 终端验证可用。
- `docker run --rm hello-world` 在用户终端成功。
- `docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi` 在用户终端成功。
- GPU 是 NVIDIA GeForce RTX 5060，约 8 GB VRAM。
- 当前 Codex 普通沙箱可能不继承 `docker` 组，可能显示 `groups => xiaolin nogroup`，直接访问 `/var/run/docker.sock` 会 permission denied。
- 在 Codex 内执行 Docker 命令时应使用已批准的提升权限执行；普通文件读写和代码编辑不需要提升权限。

## 3. 两种仓库组织方案评估

### 方案 A：直接在 LLaMAFactory fork 上建产品化分支

做法：

```bash
cd ~/projects
git clone <从 GitHub fork 页面复制的 SSH URL> llamafactory-product-mvp
cd llamafactory-product-mvp
git remote add upstream https://github.com/hiyouga/LLaMA-Factory.git
git fetch upstream
git checkout -b feature/api-mvp

mkdir -p product/{api,web,docs,docker,workspace}
```

优点：

- Codex 进入一个项目目录即可同时看到原框架和新增代码。
- 调用原框架内部脚本、examples、包结构最直接。
- 对新手心智负担最低。
- 适合快速 MVP 和源码阅读。
- 不需要处理 submodule 初始化、更新、指针提交等额外流程。

缺点：

- 自定义产品代码和上游科研框架代码混在同一个仓库。
- 后续同步 upstream 时，可能遇到业务目录和上游变更的管理问题。
- 如果未来产品代码要独立商业化，需要再拆仓或整理边界。

适合：

- 当前阶段。
- 本地 MVP。
- 快速验证 API 编排方案。
- 需要 Codex 频繁阅读 LLaMAFactory 源码。

### 方案 B：新建产品仓库，把 LLaMAFactory 作为 submodule 或 vendor 依赖

做法示意：

```text
llamafactory-mvp/
  vendor/LLaMA-Factory/
  apps/api/
  apps/web/
  workspace/
  compose.yaml
```

使用 Git submodule 时，Git 官方命令形态为：

```bash
git submodule add <URL> <path>
git clone --recurse <URL> <directory>
git pull --recurse-submodules=on-demand
```

优点：

- 产品代码和上游框架边界清晰。
- 未来独立产品化更干净。
- 可以明确锁定 LLaMAFactory 的某个 commit。
- 更符合长期工程治理。

缺点：

- 新手使用 submodule 容易踩坑：clone 后忘记初始化、更新指针未提交、分支不同步。
- Codex 修改或搜索时要跨 superproject 和 submodule 边界。
- 如果需要临时 patch LLaMAFactory，管理复杂度上升。
- MVP 阶段会把注意力从核心闭环分散到仓库治理。

适合：

- MVP 之后。
- 产品代码已经稳定。
- 需要长期维护上游和产品边界。
- 团队熟悉 Git submodule/subtree/vendor 管理。

## 4. 结论与推荐

推荐：**方案 A，直接在 fork 上建立 `feature/api-mvp` 分支。**

理由：

- 当前首要目标是跑通 MVP，不是建立长期商业化仓库治理。
- Codex 需要快速理解 LLaMAFactory 的 examples、训练入口、包结构和 CLI 行为；单仓库最省摩擦。
- 新增代码可以集中放在 `apps/api`、`apps/web`、`workspace`、`compose.yaml`，不侵入原训练核心。
- 后续当 API 编排层稳定后，再迁移到方案 B 并不困难。

工程边界：

- 不修改 LLaMAFactory 训练核心。
- 不替换 CLI 训练能力。
- 不复刻 Gradio 所有功能。
- 只新增前后端分离 MVP 所需的编排层。

## 5. 第一阶段 MVP 功能范围

只实现 LoRA SFT 本地训练闭环：

- 上传或选择一个小型 demo 数据集。
- 输入或选择本地模型路径 / 模型 ID。
- 填写少量 LoRA 参数。
- 创建训练任务。
- 生成 LLaMAFactory YAML。
- 启动 `llamafactory-cli train <yaml>` 子进程。
- 记录 task_id、pid、状态、路径。
- 轮询任务状态。
- 读取 持久化数据、stdout、stderr。
- 返回 loss、epoch、step、状态。
- 下载 YAML、日志、adapter 输出目录。

暂不做：

- 多用户。
- 登录权限。
- PostgreSQL/Redis/Celery。
- Kubernetes。
- 分布式训练。
- 模型仓库管理。
- 全量 Gradio 参数迁移。
- 在线推理服务。

## 6. 推荐 API 草案

```text
POST   /api/v1/datasets
GET    /api/v1/datasets
GET    /api/v1/models
POST   /api/v1/training/jobs
GET    /api/v1/training/jobs/{task_id}
POST   /api/v1/training/jobs/{task_id}/cancel
GET    /api/v1/training/jobs/{task_id}/logs
GET    /api/v1/training/jobs/{task_id}/artifacts
GET    /api/v1/training/jobs/{task_id}/artifacts/{artifact_name}
```

统一响应结构：

```python
class ApiResponse(BaseModel):
    success: bool
    data: dict | list | None = None
    error: dict | None = None
```

训练请求模型初稿：

```python
class TrainingRequest(BaseModel):
    model_name_or_path: str
    dataset: str
    finetuning_type: str = "lora"
    stage: str = "sft"
    template: str = "default"
    output_dir: str | None = None

    learning_rate: float = Field(default=5e-5, gt=0)
    num_train_epochs: float = Field(default=1.0, gt=0)
    per_device_train_batch_size: int = Field(default=1, ge=1)
    gradient_accumulation_steps: int = Field(default=1, ge=1)
    cutoff_len: int = Field(default=1024, ge=128)

    lora_rank: int = Field(default=8, ge=1)
    lora_alpha: int = Field(default=16, ge=1)
    lora_dropout: float = Field(default=0.0, ge=0, le=1)
```

任务状态模型初稿：

```python
class TaskStatus(BaseModel):
    task_id: str
    status: Literal["queued", "running", "succeeded", "failed", "cancelled"]
    pid: int | None = None
    current_step: int | None = None
    total_steps: int | None = None
    epoch: float | None = None
    loss: float | None = None
    message: str | None = None
```

## 7. 状态追踪设计

状态来源按优先级组合，不要只依赖单一文件：

1. API 内部任务记录。
2. 子进程是否存活。
3. stdout/stderr 日志。
4. LLaMAFactory 输出目录下的 `trainer_state.json`。
5. output 目录中的产物文件。

前端第一阶段使用短轮询：

```text
GET /api/v1/training/jobs/{task_id}
```

间隔建议 5 秒。

不要在 HTTP 请求函数里同步执行训练。API 只创建任务并启动子进程，立即返回 `task_id`。

## 8. Codex 新会话首条建议指令

进入项目目录后启动：

```bash
cd ~/projects/llamafactory-product-mvp
codex
```

建议给 Codex 的第一条消息：

```text
请阅读本文件和当前仓库结构。目标是在 LLaMAFactory fork 上做前后端分离 MVP。

约束：
- 不修改 LLaMAFactory 训练核心。
- 不使用 Gradio。
- 第一阶段只做 LoRA SFT 本地训练闭环。
- 新代码优先放在 product下
- Docker 命令在 Codex 中可能需要提升权限执行。

请先完成只读探索：
1. 找到 LLaMAFactory CLI 训练入口。
2. 找到 examples 中最适合 LoRA SFT demo 的 YAML。
3. 确认 trainer_state.json 或训练状态文件通常写到哪里。
4. 根据现有代码结构，给出 apps/api 的实现计划。

先不要改代码，先输出实现计划和你需要确认的问题。
```

## 9. 初始环境验证命令

在用户普通 WSL 终端中：

```bash
docker run --rm hello-world
docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
```

在项目目录中：

```bash
git remote -v
git branch
python --version
```

如果 Codex 内 Docker 命令出现 `/var/run/docker.sock` permission denied，不要先改系统配置；这可能是 Codex 沙箱未继承 docker 组，应让 Codex 使用提升权限执行 Docker 命令。

## 10. 成功标准

第一阶段完成时，应能证明：

- FastAPI Swagger 中能看到训练请求模型。
- 前端或 Swagger 可以提交训练任务。
- 后端能生成可检查的 LLaMAFactory YAML。
- 后端能拉起 `llamafactory-cli train`。
- 任务状态能从 `queued/running` 变为 `succeeded/failed`。
- 前端或 API 能读取 loss、epoch、step 或日志尾部。
- 用户能下载生成的 YAML、stdout/stderr 日志和训练输出目录中的产物。