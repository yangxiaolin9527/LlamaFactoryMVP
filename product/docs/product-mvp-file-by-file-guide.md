# LLaMAFactory Product MVP 逐文件讲解版

> 目标：让你可以按文件把整个 MVP 讲给别人听，也能据此自己改。

## 1. 这个 MVP 到底在做什么

它没有重写 LLaMAFactory 的训练逻辑，只是在外面加了一层“产品化编排层”：

- 前端负责收集参数。
- FastAPI 负责接单、校验、生成 YAML、启动训练进程、查状态、提供下载。
- LLaMAFactory 负责真正训练。

可以把它理解成：

> “LLaMAFactory 是发动机，`product/api` 是控制台和调度器，`product/web` 是仪表盘。”

---

## 2. `product/api/main.py`

这个文件负责创建 FastAPI 应用。

关键职责：

- 创建 `Workspace`，也就是 `product/workspace` 这个运行目录。
- 创建 `DatasetService`，负责数据集列表和上传。
- 创建 `ModelService`，负责推荐模型、本地模型注册和模型 ZIP 上传。
- 创建 `JobManager`，负责任务队列和训练进程。
- 注册 `/api/v1/*` 路由。
- 挂载静态前端 `product/web/index.html`。

你可以把它理解成总入口：

```python
app = create_app()
```

这里还保留了 `start_job_runner` 参数，方便测试时不启动后台训练循环。

---

## 3. `product/api/routes.py`

这个文件定义所有 HTTP 接口。

### 数据接口

- `GET /api/v1/datasets`
- `POST /api/v1/datasets`
- `GET /api/v1/models`
- `POST /api/v1/models/local`
- `POST /api/v1/models/upload`

### 训练接口

- `POST /api/v1/training/jobs`
- `GET /api/v1/training/jobs`
- `GET /api/v1/training/jobs/{task_id}`
- `POST /api/v1/training/jobs/{task_id}/cancel`
- `DELETE /api/v1/training/jobs/{task_id}`
- `GET /api/v1/training/jobs/{task_id}/logs`
- `GET /api/v1/training/jobs/{task_id}/metrics`
- `GET /api/v1/training/jobs/{task_id}/artifacts`
- `GET /api/v1/training/jobs/{task_id}/artifacts/{artifact_name}`

这个文件还有一个核心点：

- 所有接口都返回统一结构 `ApiResponse`
- Pydantic 模型会被 FastAPI 自动拿去生成 OpenAPI 文档

所以你可以直接把 Swagger 看成“接口说明书”，它是自动生成的，不是手写的。

---

## 4. `product/api/schemas.py`

这个文件定义数据结构。

主要模型：

- `TrainingRequest`：前端提交训练时的输入模型
- `TaskStatus`：任务状态
- `DatasetInfo`：数据集条目
- `ModelInfo`：模型条目
- `LocalModelRequest`：注册本地模型目录的请求
- `LogsResponse`：日志输出
- `MetricsResponse` / `MetricPoint`：loss 曲线数据
- `ArtifactInfo`：可下载文件条目

这就是 FastAPI 自动生成 Swagger 的基础。
因为 FastAPI 会读取这些 Pydantic 模型，生成：

- 请求 schema
- 响应 schema
- `/docs` 页面
- `/openapi.json`

---

## 5. `product/api/storage.py`

这个文件负责所有文件系统操作。

它做几件事：

- 定义 `product/workspace` 的目录结构
- 统一读写 JSON
- 读取日志尾部
- 安全解析 artifact 下载
- 生成 `output.zip`
- 管理运行期数据集、模型、job、临时文件目录

这里最重要的是“不要直接公开目录”。

它只允许下载白名单里的文件名：

- `train.yaml`
- `stdout.log`
- `stderr.log`
- `running_log.txt`
- `trainer_log.jsonl`
- `output.zip`

这样可以避免路径穿越和误公开文件。

---

## 6. `product/api/datasets.py`

这个文件负责数据集。

它支持两类数据：

### 内置数据集

来自仓库里的 `data/dataset_info.json`，例如：

- `identity`
- `alpaca_en_demo`
- `alpaca_zh_demo`

### 上传 Alpaca 数据集

用户上传一个严格 Alpaca JSON：

```json
[
  {"instruction": "...", "input": "...", "output": "..."},
  {"instruction": "...", "output": "..."}
]
```

它会做校验：

- 必须是 `.json`
- 必须能解析成 JSON
- 顶层必须是数组
- 每条样本必须有非空 `instruction` 和 `output`

通过后会写到：

```text
product/workspace/datasets/uploaded/
```

并自动更新：

```text
product/workspace/datasets/dataset_info.json
```

### 上传 ShareGPT 数据集

ShareGPT 是多轮对话格式。当前 MVP 支持 `.json`，每条样本至少要有一条 `human` 和一条 `gpt` 消息：

```json
[
  {
    "conversations": [
      {"from": "human", "value": "你好"},
      {"from": "gpt", "value": "你好，我可以帮你什么？"}
    ],
    "system": "你是助手"
  }
]
```

它写入 `dataset_info.json` 时会设置：

- `formatting: sharegpt`
- `columns.messages: conversations`
- `tags.user_tag: human`
- `tags.assistant_tag: gpt`

这里要区分两个词：

- `formatting`：数据集的读取格式，只有 `alpaca/sharegpt` 这类值。
- `template`：模型聊天模板，例如 `qwen3_nothink/qwen/llama3`。

数据格式负责“怎么读 JSON”，聊天模板负责“怎么把消息拼成模型输入”。

---

## 7. `product/api/models.py`

这个文件负责模型列表和模型来源管理。

它支持三种模型来源：

- `recommended`：预置的 HuggingFace model id，例如 `Qwen/Qwen3-4B-Instruct-2507`。
- `local`：用户注册本机已有模型目录。
- `uploaded`：用户上传 ZIP，后端解压到 `product/workspace/models/<model_id>/`。

注册本地模型和上传 ZIP 都会检查目录里是否存在 `config.json`。这是 HuggingFace/Transformers 模型目录的最低识别标志之一。

为什么下拉里的 HuggingFace model id 会自动下载？

因为我们最终生成的 YAML 里有：

```yaml
model_name_or_path: Qwen/Qwen3-4B-Instruct-2507
```

LLaMAFactory 会把它交给底层 Transformers，代码路径在 `src/llamafactory/model/loader.py`，核心调用是 `AutoTokenizer.from_pretrained()`、`AutoConfig.from_pretrained()`、`AutoModelForCausalLM.from_pretrained()`。当 `model_name_or_path` 是 HuggingFace repo id 且本地缓存没有权重时，Transformers 会去 HuggingFace 下载。

如果你选择本地注册或上传模型，`ModelService.resolve_model_path()` 会在创建 job 前把界面上的模型 id 翻译成本地目录路径，再写入训练请求。

---

## 8. `product/api/yaml_builder.py`

这个文件把前端参数翻译成 LLaMAFactory YAML。

例如：

- `model_name_or_path`
- `dataset`
- `template`
- `cutoff_len`
- `max_samples`
- `lora_rank`
- `lora_alpha`
- `lora_dropout`
- `learning_rate`
- `num_train_epochs`
- `gradient_accumulation_steps`

它还补了一些固定默认值：

- `stage: sft`
- `finetuning_type: lora`
- `report_to: none`
- `plot_loss: true`

你可以把它理解成“表单字段 -> 训练配置文件”的翻译器。

---

## 9. `product/api/jobs.py`

这是整个 MVP 最关键的文件。

它负责：

- 创建 job
- 写 `request.json`
- 写 `train.yaml`
- 启动训练子进程
- 轮询 queued job
- 记录 pid、return code、状态
- 读取进度和日志
- 支持取消任务
- 支持删除已结束任务
- 读取 loss 曲线数据

### 运行模型

同一时刻只跑一个训练任务。

### 默认训练命令

```bash
llamafactory-cli train <train.yaml>
```

### 监控来源

它从这些文件读状态：

- `running_log.txt`
- `trainer_log.jsonl`
- `trainer_state.json`
- `stdout.log`
- `stderr.log`

### 这些日志是谁写的

原框架里的 `LogCallback` 会写：

- `current_steps`
- `total_steps`
- `loss`
- `epoch`
- `percentage`
- `elapsed_time`
- `remaining_time`

所以我们的 API 不是自己“算训练过程”，而是“读原框架已经写好的数据”。

### stdout 和 stderr

`stdout.log` 和 `stderr.log` 是训练子进程的两个标准输出流。很多 Python/Transformers/tqdm 日志会写到 stderr，这并不代表错误。真正判断失败要看：

- job status 是否为 `failed`
- 子进程 return code 是否非 0
- `status.json` 的 message
- `stderr.log` 中是否有 traceback 或明确 error

所以前端现在叫 `Process Logs`，不再把 stderr 简化理解成“错误日志”。

### loss 曲线

loss 曲线来自 `output/trainer_log.jsonl`。LLaMAFactory 的 `LogCallback` 会持续写 JSON 行，字段包括：

- `current_steps`
- `total_steps`
- `loss`
- `eval_loss`
- `lr`
- `epoch`
- `percentage`
- `elapsed_time`
- `remaining_time`

后端的 `read_metrics()` 把这些行解析成 `MetricPoint`，前端用 Canvas 实时画线。

---

## 10. `product/web/index.html`

这是静态前端，不依赖 React/Vue。

它负责：

- 选择数据集
- 上传 Alpaca 或 ShareGPT 数据集
- 选择推荐模型
- 注册本地模型目录
- 上传模型 ZIP
- 自定义模型路径
- 设置 LoRA 参数
- 创建任务
- 查看和管理 job 列表
- 查看 status、loss、epoch
- 实时绘制 loss 曲线
- 拉日志
- 下载产物

顶部已经补了：

- `Swagger`
- `OpenAPI`

现在 `Model` 区块分成两种：

- 推荐 HuggingFace model id
- 本地已存在模型目录
- ZIP 上传模型
- 临时自定义模型 id 或路径

这适合当前 MVP，也方便你后续扩展。

前端仍然是一个静态 HTML 文件。loss 曲线用原生 Canvas 绘制，所以目前不需要 React/Vue。什么时候需要前端框架？当你开始做复杂状态管理、多页面、权限、组件复用、长表格筛选、实时 WebSocket 监控时，再引入框架才更合理。

---

## 11. `product/docs/progress.md`

这是阶段进展日志。

规则：

- 最新记录放最上面
- 第一条写详细一点
- 以后每次新增都往前插

它的作用是让你之后快速知道：

- 做了什么
- 怎么运行
- 怎么验证
- 还有哪些边界

---

## 12. `product/docs/llamafactory-mvp-codex-brief.md`

这是项目总背景。

它解释了：

- 为什么做这个 MVP
- 为什么放在 fork 上
- 为什么先做 API + 静态前端
- 为什么先不做数据库和 Docker 化

如果别人问“你为什么这么拆”，先看这个。

---

## 13. `product/docs/deployment-fastapi-docker-storage.md`

这是后续部署和存储路线的参考。

它告诉你：

- 为什么容器内文件不能当长期存储
- 为什么未来要做 Bind Mount / 对象存储
- 为什么先单机，后 Docker Compose，再平台化

这份文档不是现在必须实现的内容，但它决定了未来怎么演进。

---

## 14. 你问的几个核心问题

### Swagger 是什么

就是 FastAPI 自动生成的交互式 API 文档页面。  
它基于 Pydantic 模型和路由签名生成。

### 当前调用了 LLaMAFactory 哪些底层能力

MVP 没有直接 import LLaMAFactory 的训练函数，而是生成 YAML 后运行：

```bash
llamafactory-cli train <train.yaml>
```

这会进入原框架的 CLI、参数解析、数据加载、模板处理、模型加载、Trainer 和 callback。关键代码位置：

- CLI 入口：`src/llamafactory/launcher.py`
- 训练调度：`src/llamafactory/train/tuner.py`
- 数据读取：`src/llamafactory/data/loader.py`
- 数据格式转换：`src/llamafactory/data/converter.py`
- 聊天模板：`src/llamafactory/data/template.py`
- 模型加载：`src/llamafactory/model/loader.py`
- 训练日志：`src/llamafactory/train/callbacks.py`

### 常见参数怎么理解

- `LoRA Rank`：低秩矩阵的秩，越大可训练容量越强，也更耗显存和存储。
- `LoRA Alpha`：LoRA 更新的缩放系数，通常和 rank 一起调。
- `LoRA Dropout`：LoRA 分支的 dropout，数据少时可降低过拟合风险。
- `Cutoff Len`：样本 token 截断长度。太短会截掉上下文，太长会显著增加显存。
- `Learning Rate`：学习率，决定每次参数更新步子多大。
- `Epochs`：训练集重复训练多少轮。
- `Max Samples`：本次最多取多少条样本，MVP 默认小样本用于快速验证。
- `Grad Accum`：梯度累积步数，用多个小 batch 模拟更大的有效 batch。

### output.zip 包含什么

`output.zip` 是当前 job 的 `output/` 目录压缩包。它通常包含：

- `adapter_model.safetensors`：LoRA adapter 权重。
- `adapter_config.json`：LoRA adapter 配置。
- tokenizer/processor 相关文件。
- `trainer_state.json`：Trainer 状态。
- `trainer_log.jsonl`：训练指标日志。
- `running_log.txt`：LLaMAFactory 日志。
- checkpoint 目录，如果训练过程中保存了 checkpoint。

在当前 LoRA SFT 配置下，它通常不是完整基座模型权重。它包含的是微调得到的 adapter 权重，需要和原 base model 一起加载。若想得到可单独部署的完整模型，需要后续增加 merge/export 流程。

### 为什么现在已经有 loss 曲线

现在已经新增了。后端读取 `trainer_log.jsonl`，前端用 Canvas 实时绘制，不依赖前端框架。

### 为什么之前没有 loss 曲线

第一版前端只展示最新 loss，没有把历史点画出来。原 LLaMAFactory 早已在 `trainer_log.jsonl` 写了曲线数据，所以这次只需要补 API 和前端渲染。

### 需要前端框架吗

现在不需要。  
这个规模用原生 HTML/CSS/JS 更轻。

### 能不能换成简单机器学习 demo

可以，建议作为第二条 demo 路线保留。  
比如线性回归/梯度下降，能帮助你理解 job 生命周期，但不要和真实 LLaMAFactory 训练混在一起。

---

## 15. 你自己后续怎么改

记住这条链路：

- 改输入字段：`schemas.py`
- 改训练 YAML：`yaml_builder.py`
- 改后端路由：`routes.py`
- 改模型来源：`models.py`
- 改任务状态：`jobs.py`
- 改页面展示：`web/index.html`

如果你要解释整个系统，只要把“前端表单 -> API -> YAML -> llamafactory-cli -> 日志 -> 前端轮询”这条链路讲清楚就够了。
