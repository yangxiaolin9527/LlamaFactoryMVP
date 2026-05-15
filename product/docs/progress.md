# Progress

本文记录 `product/` 产品化 MVP 的阶段性进展。新增记录应放在最上方，保持“最新在前”。

## 2026-05-08 - Jobs 管理、loss 曲线、模型管理与 ShareGPT 上传

**技术栈：** FastAPI + Pydantic + 静态 HTML/CSS/Canvas JS + JSON 文件元数据 + LLaMAFactory trainer 日志解析

### 完成内容

- 前端 `Jobs` 表格新增操作列，支持选择任务、取消 queued/running 任务、删除 succeeded/failed/cancelled 任务。
- 后端新增 `DELETE /api/v1/training/jobs/{task_id}`，只允许删除已结束任务，避免误删仍在运行的训练目录。
- 后端新增 `GET /api/v1/training/jobs/{task_id}/metrics`，从 LLaMAFactory `trainer_log.jsonl` 读取 loss/eval_loss/epoch/step/lr 等时间序列。
- 前端新增 Canvas loss 曲线，不引入 React/Vue 或图表库，继续保持零 Node 依赖。
- 数据集上传从“仅 Alpaca”扩展到 `alpaca` 和 `sharegpt` 两种 JSON 格式，并在 `dataset_info.json` 中写入对应 `formatting`、`columns`、`tags`。
- 模型区块新增三类来源：
  - `recommended`：推荐的 HuggingFace model id。
  - `local`：注册本机已有模型目录。
  - `uploaded`：上传 ZIP 后解压到 `product/workspace/models/<model_id>/`。
- 新增 `product/api/models.py`，专门管理推荐模型、本地模型注册、模型 ZIP 上传和 model id 到本地路径的解析。
- 前端把 `Logs` 改名为 `Process Logs`，因为很多框架日志会写入 `stderr.log`，这不等于训练失败。
- 文档更新为逐文件讲解版，补充 template、dataset formatting、模型下载来源、stderr、output.zip 内容说明。

### 新增 API

- `POST /api/v1/models/local`
- `POST /api/v1/models/upload`
- `DELETE /api/v1/training/jobs/{task_id}`
- `GET /api/v1/training/jobs/{task_id}/metrics`

### 关键解释

- `template` 是 LLaMAFactory 的聊天模板，决定消息如何变成模型 token 序列，例如 `qwen3_nothink`、`qwen`、`llama3`。
- `formatting` 是数据集格式，决定 JSON 怎么被读取，例如 `alpaca` 或 `sharegpt`。
- HuggingFace model id 会触发下载，是因为 LLaMAFactory 底层调用 Transformers 的 `from_pretrained()` 加载 `model_name_or_path`。
- `output.zip` 是当前 job 的 `output/` 目录压缩包；LoRA SFT 成功后通常包含 adapter 权重、adapter 配置、tokenizer/processor 文件、trainer 状态和日志。它通常不是完整 base model 权重，除非训练配置改成全量保存或导出合并模型。

### 验证结果

```bash
.venv/bin/pytest product/api/tests -q
# 25 passed
```

## 2026-05-08 - 第一阶段 FastAPI + 静态前端 MVP

**技术栈：** Python 3.13 + uv + FastAPI + Pydantic + PyYAML + 静态 HTML/CSS/JS + JSON 文件元数据 + LLaMAFactory CLI 子进程编排

### 完成内容

- 在 `product/api` 下新增前后端分离 MVP 的后端编排层，不修改 LLaMAFactory 训练核心。
- 使用 `uv` 创建项目虚拟环境 `.venv`，并基于 `pyproject.toml` 安装完整项目依赖。
- 在 `pyproject.toml` 中补充 `python-multipart`，用于 FastAPI `multipart/form-data` 文件上传。
- 在 `.gitignore` 中忽略 `product/workspace/`，避免上传数据集、训练任务、日志和产物进入版本控制。
- 新增静态前端 `product/web/index.html`，由 FastAPI 托管，作为第一阶段极简操作台。

### 后端模块架构

`product/api` 采用小模块拆分：

- `main.py`：创建 FastAPI app，挂载 API 路由和静态前端。
- `routes.py`：定义 `/api/v1/*` REST API。
- `schemas.py`：定义请求、响应、任务状态、日志、产物等 **Pydantic 模型**。
- `storage.py`：管理 `product/workspace` 目录、JSON 读写、artifact 安全下载和 `output.zip` 生成。
- `datasets.py`：读取内置 demo 数据集，支持上传严格 Alpaca JSON 数据集并生成 product 专用 `dataset_info.json`。
- `yaml_builder.py`：根据训练请求生成 LLaMAFactory YAML。
- `jobs.py`：实现单机单任务队列、子进程启动、取消、状态刷新、日志读取和进度解析。
- `tests/`：覆盖数据集上传、YAML 生成、任务队列、artifact 安全、OpenAPI schema 等核心行为。

### API 能力

已实现接口：

- `GET /api/v1/health`
- `GET /api/v1/datasets`
- `POST /api/v1/datasets`
- `GET /api/v1/models`
- `POST /api/v1/training/jobs`
- `GET /api/v1/training/jobs`
- `GET /api/v1/training/jobs/{task_id}`
- `POST /api/v1/training/jobs/{task_id}/cancel`
- `GET /api/v1/training/jobs/{task_id}/logs`
- `GET /api/v1/training/jobs/{task_id}/artifacts`
- `GET /api/v1/training/jobs/{task_id}/artifacts/{artifact_name}`

统一 JSON 响应结构：

```json
{
  "success": true,
  "data": {},
  "error": null
}
```

### 训练编排设计

- 创建训练任务时生成 `train.yaml`，任务初始状态为 `queued`。
- 后台 worker 采用单机单任务队列，同一时间只运行一个训练子进程。
- 默认真实训练命令为：

```bash
llamafactory-cli train <generated-train.yaml>
```

- 子进程环境会设置：

```bash
LLAMABOARD_ENABLED=1
LLAMABOARD_WORKDIR=<job-output-dir>
```

- 状态来源按优先级组合：
  - API 自身 `status.json`
  - 子进程 pid/return code
  - `stdout.log`
  - `stderr.log`
  - LLaMAFactory `output/running_log.txt`
  - LLaMAFactory `output/trainer_log.jsonl`
  - `output/trainer_state.json`

### 工作区目录

运行时数据统一写入：

```text
product/workspace/
  datasets/
    uploaded/
    dataset_info.json
  jobs/
    <task_id>/
      request.json
      status.json
      train.yaml
      stdout.log
      stderr.log
      output/
  tmp/
```

该目录已加入 `.gitignore`，未来 Docker 化时可作为 Bind Mount 的数据根目录。

### 前端能力

`product/web/index.html` 是零 Node 依赖静态单页，当前支持：

- 选择内置数据集。
- 上传 Alpaca JSON 数据集。
- 输入模型路径或 HuggingFace model id。
- 设置 LoRA SFT 常用参数。
- 创建训练任务。
- 查看任务列表。
- 轮询任务状态。
- 查看日志尾部。
- 取消任务。
- 下载 YAML、stdout、stderr、LLaMAFactory 日志和 `output.zip`。

### 使用方式

创建并使用虚拟环境：

```bash
uv venv --python 3.13
uv pip install -e . fastapi uvicorn python-multipart pydantic pyyaml pytest httpx
source .venv/bin/activate
```

启动服务：

```bash
uvicorn product.api.main:app --host 127.0.0.1 --port 8000
```

访问入口：

- 前端：`http://127.0.0.1:8000/`
- Swagger：`http://127.0.0.1:8000/docs`
- OpenAPI：`http://127.0.0.1:8000/openapi.json`

### 验证结果

已完成验证：

```bash
.venv/bin/pytest product/api/tests -q
# 18 passed

.venv/bin/ruff check product/api
# All checks passed!

.venv/bin/ruff format --check product/api
# 14 files already formatted
```

服务 smoke 验证：

- `GET /api/v1/health` 返回成功。
- `GET /openapi.json` 能看到 `TrainingRequest` schema 和训练接口。
- `GET /` 能返回静态前端页面。

### 已知边界

- 第一阶段无登录、多用户、权限隔离和数据库。
- 第一阶段只支持 LoRA SFT。
- 上传数据集只支持严格 Alpaca JSON，不支持 JSONL/ShareGPT 上传。
- 同一时刻只运行一个训练任务，适配本地单 GPU MVP。
- Docker Compose、反向代理、PostgreSQL、Redis、独立 worker 和对象存储放到后续阶段。
