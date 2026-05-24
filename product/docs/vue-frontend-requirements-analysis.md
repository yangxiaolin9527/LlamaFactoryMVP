# Vue3 前端 — lm.md 开发要求分析

> 基于当前 `product/web-vue/` 已实现的 Vue3 前端，逐条评估 `lm.md` 中的要求是否合理、是否需要改动、以及改动方案。

---

## 1. 训练任务管理（创建/编辑/删除/监控/日志）

| 子功能 | 状态 | 分析 |
|--------|------|------|
| 创建 | ✅ 已实现 | Training 页面完整覆盖 |
| 删除 | ✅ 已实现 | Dashboard/JobTable 支持 |
| 状态监控 | ✅ 已实现 | 5 秒轮询 + StatusCards + JobTable |
| 日志查看 | ✅ 已实现 | JobDetail → 三标签页（running_log/stdout/stderr） |
| 编辑 | ❌ 不做 | 训练任务提交即排队运行，无法中途修改超参。已完成任务的参数编辑无实际意义。建议替代方案：表单内已有 Preview 确认 + Save/Load Config 复用配置。 |

## 2. 任务表格字段

lm.md 要求：任务名称、任务描述、训练方法、训练模型、训练数据集、创建人、创建时间、任务状态、操作列

| 字段 | 判断 | 分析 |
|------|------|------|
| 训练方法 | ✅ 已有 | `stage` + `finetuning_type` |
| 训练模型 | ✅ 已有 | `model_name_or_path` |
| 训练数据集 | ✅ 已有 | `dataset` |
| 任务状态 | ✅ 已有 | 彩色 Tag（queued/running/succeeded/failed/cancelled） |
| 操作列 | ✅ 已有 | View / Cancel / Delete |
| 任务名称 | ✅ **建议添加** | 当前 task_id 自动生成（`job_20260523_143000_a1b2c3d4`），不直观。需后端 Schema 增加 `name` 可选字段 |
| 创建时间 | ✅ **建议添加** | 后端 `JobRecord` 已有 `created_at`，需在 `TaskStatus` 中暴露。当前可用 task_id 中的时间戳做前端临时方案 |
| 任务描述 | ⚠️ 低优先级 | 名称已足够区分任务。长文本描述增加表单负担，多数用户不填 |
| 创建人 | ❌ 不做 | 需要完整的用户认证体系（登录/鉴权/用户表），当前 MVP 无此基础设施 |

**改动方案**：JobTable 增加"名称"和"创建时间"两列。名称列——需后端同步（Schema 加 `name: str | None`）。创建时间列——优先从 `JobRecord.created_at` 读取；在 Schema 同步前，可从 task_id 中解析时间戳作为临时显示。

## 3. 任务详情（基本信息 / LOSS / 准确率 / 日志）

| 子功能 | 判断 | 分析 |
|--------|------|------|
| 基本信息 | ✅ 已有 | 6 张统计卡片（ID/Status/Type/Progress/Step/Loss/Epoch） |
| LOSS 曲线 | ✅ 已有 | Chart.js 折线图，含 eval_loss 叠加 |
| 训练日志 | ✅ 已有 | 三标签页日志查看器 |
| 准确率曲线 | ❌ 不做 | 这是分类任务的指标。LLM 微调（SFT/DPO/KTO）的核心指标是 loss/eval_loss——模型在预测下一个 token，没有"分类准确率"的概念。eval_loss 已经是模型泛化能力的正确衡量 |

## 4. 模型评估信息

| 判断 | 分析 |
|------|------|
| ✅ 需补充 | 后端已有全套 Evaluation API（`/api/v1/evaluation/*`），前端当前只有创建评估任务的表单，**缺少评估结果查看页面**。需新增：已完成评估任务的指标展示（BLEU/ROUGE）、预测样本预览 |

**改动方案**：两个方向可选——
- a) 在 JobDetailView 中增加评估任务专属的指标卡片
- b) 新增独立的 EvaluationResultView

由于评估任务的输出格式与训练任务不同（评估输出包含 BLEU/ROUGE 等指标文件），建议先确认后端评估输出文件的格式，再设计前端展示。

## 5. 模型量化

| 判断 | 分析 |
|------|------|
| ⚠️ 已在 Export 中覆盖，无需独立页面 | LlamaFactory 的量化是导出流程的子步骤（GPTQ 2/3/4/8-bit），Export 页面已包含 `export_quantization_bit`、`export_quantization_dataset`、`export_device` 等字段。拆成独立页面反而割裂工作流——用户配完量化后还需跳转到导出页填目录 |

## 6. 模型导出

| 判断 | 分析 |
|------|------|
| ✅ 已实现 | Export 页面完整覆盖：merge adapter、量化、分片大小、legacy format、Hub 上传 |

## 7. 模型部署

| 判断 | 分析 |
|------|------|
| ❌ 超出 LlamaFactory 范围 | LlamaFactory 是训练微调框架，职责边界到"导出模型"为止。部署到 vLLM/Ollama/TGI/Triton 是下游推理平台的职责。硬加部署模块等于把训练平台做成推理平台，超出项目定位。替代方案：Export 页面增加"部署指引"提示，说明导出后的模型可对接哪些推理工具 |

---

## 总结

### 当前完成状态（逐条对照 lm.md）

| # | lm.md 要求 | 状态 | 实现位置 |
|---|-----------|------|---------|
| 1 | 训练任务创建 | ✅ 已实现 | TrainingView → TrainingForm |
| 1 | 训练任务删除 | ✅ 已实现 | JobTable / JobDetailView |
| 1 | 训练任务状态监控 | ✅ 已实现 | Dashboard StatusCards + 5s 轮询 |
| 1 | 训练任务日志查看 | ✅ 已实现 | JobDetailView → JobLogViewer |
| 1 | 训练任务编辑 | ❌ 不做 | 训练任务不可中途修改参数 |
| 2 | 任务名称 | ✅ 已实现 | JobTable "Name" 列 + TrainingForm 输入框 |
| 2 | 任务描述 | ⚠️ 低优先级 | 名称已足够区分，暂不添加 |
| 2 | 训练方法（方法+模型+数据集） | ✅ 已实现 | JobTable "Model"、"Dataset"列；finetuning_type/stage 在详情中展示 |
| 2 | 创建人 | ❌ 不做 | 需要用户系统 |
| 2 | 创建时间 | ✅ 已实现 | JobTable "Created" 列（task_id 解析） |
| 2 | 任务状态 | ✅ 已实现 | 彩色 Tag（queued/running/succeeded/failed/cancelled） |
| 2 | 操作列 | ✅ 已实现 | View / Cancel / Delete |
| 3 | 任务详情—基本信息 | ✅ 已实现 | JobStatusCard（ID/Status/Type/Step/Loss/Epoch） |
| 3 | 任务详情—LOSS 曲线 | ✅ 已实现 | JobLossChart（含 eval_loss 叠加） |
| 3 | 任务详情—准确率曲线 | ❌ 不做 | LLM 微调无 accuracy，eval_loss 是正确替代 |
| 3 | 任务详情—训练日志 | ✅ 已实现 | JobLogViewer（三标签页） |
| 4 | 模型评估信息 | ✅ 已实现 | EvaluationView（表单 + 评估结果表格） |
| 5 | 模型量化 | ✅ 已覆盖 | Export 页面（export_quantization_bit 等字段） |
| 6 | 模型导出 | ✅ 已实现 | ExportView |
| 7 | 模型部署 | ❌ 超出范围 | 不属于训练框架职责 |

## Dashboard 任务表格字段说明

| 列名 | 含义 | 数据来源 | 示例值 |
|------|------|---------|--------|
| **Name** | 用户创建任务时填写的名称（可选） | `TaskStatus.name` | `my-sft-experiment` |
| **Task ID** | 系统自动生成的唯一标识 | `TaskStatus.task_id` | `job_20260523_143000_a1b2c3d4` |
| **Model** | 使用的模型名称或路径 | `TaskStatus.model_name_or_path` | `Qwen/Qwen3-4B-Instruct-2507` |
| **Dataset** | 使用的数据集标识 | `TaskStatus.dataset` | `alpaca_en_demo` |
| **Type** | 任务类型 | `TaskStatus.job_type` | `train`（蓝色）、`eval`（绿色）、`export`（紫色） |
| **Created** | 任务创建时间 | 从 task_id 中的时间戳解析 | `2026-05-23 14:30:00` |
| **Status** | 任务当前状态 | `TaskStatus.status` | `queued`（排队中）、`running`（运行中）、`succeeded`（成功）、`failed`（失败）、`cancelled`（已取消） |
| **Progress** | 训练进度百分比 | `TaskStatus.percentage` | `45%`（进度条 + 数值） |
| **Loss** | 当前损失值（越小越好） | `TaskStatus.loss` | `2.3456`（4 位小数） |
| **Message** | 状态描述或错误信息 | `TaskStatus.message` | `Training succeeded.` |
| **Actions** | 可执行操作 | — | View（查看详情）、Cancel（取消排队/运行中任务）、Delete（删除已完成任务） |

### Status 状态流转

```
queued ──→ running ──→ succeeded
  │           │
  └──→ cancelled    └──→ failed
```

- **queued**：任务已创建，等待 GPU 资源
- **running**：正在执行训练/评估/导出
- **succeeded**：任务成功完成
- **failed**：任务异常退出（查看 Message 列和日志了解原因）
- **cancelled**：用户主动取消

### Type 类型说明

| 类型 | 含义 | 对应 API |
|------|------|---------|
| `train` | 训练任务（SFT/DPO/KTO 等） | `POST /api/v1/training/jobs` |
| `eval` | 评估任务（计算 BLEU/ROUGE 等指标） | `POST /api/v1/evaluation/jobs` |
| `export` | 导出任务（合并 adapter + 量化 + 导出） | `POST /api/v1/exports/jobs` |

---

## 不需要做的项目（及原因）

| 项目 | 原因 |
|------|------|
| 任务编辑 | 训练任务不可中途修改参数，取消重建是正确做法 |
| 准确率曲线 | LLM 微调无 accuracy，eval_loss 是正确替代指标 |
| 创建人字段 | 无用户系统，加假字段毫无意义 |
| 量化独立页面 | 已在 Export 中完整覆盖 |
| 模型部署模块 | 超出训练框架范围 |
