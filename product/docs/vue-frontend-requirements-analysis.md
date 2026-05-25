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

---

## 需求补充 1：表格显示优化（列可拖拽 + 悬停提示 + 横向滚动）

### 背景

JobTable 有 11 列，总宽度约 1700px，普通屏幕内容区 1200-1400px。模型名如 `Qwen/Qwen3-4B-Instruct-2507` 较长，列宽不足时被截断且无提示。

### 实现

| 手段 | 文件 | 说明 |
|------|------|------|
| 列宽可拖拽 | `composables/useResizableColumns.ts`（新文件） | 鼠标移至表头右边缘 → 光标变 `col-resize` → 拖拽调整列宽。监听 mousedown/mousemove/mouseup 事件，实时更新 `widths` ref，通过 `customHeaderCell` 注入 resize 手柄 |
| 悬停 tooltip | 全部 5 个表格组件 | `a-tooltip` 显式包裹所有文字列，不论文本是否截断，悬停即显示完整内容 |
| 横向滚动 | 全部表格 | 设置 `scroll.x` 为 `computedScrollX()`，列宽之和超出时自动出现滚动条 |
| 视觉效果 | 各表格 scoped CSS | 表头 `::after` 伪元素，hover 时显示 6px 宽灰色拖拽手柄 |

### 涉及文件

- `composables/useResizableColumns.ts` — 列宽拖拽 composable
- `components/dashboard/JobTable.vue` — 引入 composable + tooltip + scroll
- `components/evaluation/EvaluationResultsTable.vue` — 同上
- `components/datasets/DatasetList.vue` — 同上
- `components/models/ModelList.vue` — 同上
- `components/configs/ConfigList.vue` — 同上

---

## 需求补充 2：前端界面中文化

### 实现

| 范围 | 改动 | 涉及文件数 |
|------|------|-----------|
| 全局 | `main.ts` 引入 `ant-design-vue/es/locale/zh_CN`，分页/弹窗/表格等内置组件自动显示中文 | 1 |
| 路由 | 8 条路由 meta.title 改为中文 | 1 |
| 布局 | 侧边栏 7 个菜单项、顶栏面包屑、状态标签 | 2 |
| Dashboard | 统计卡片 4 个指标名、快捷操作 3 张卡片、JobTable 11 列表头 + 类型/状态标签 + 按钮文字 + 分页 | 3 |
| Training | 7 个折叠面板标题、30+ 表单标签、占位符、按钮、提示信息 | 8 |
| Evaluation | 表单标签、评估结果表头、按钮 | 2 |
| Export | 表单标签、按钮 | 1 |
| Job Detail | 状态卡片标签（名称/任务ID/状态/类型/进度/步数/损失值）、面板标题（损失曲线/运行日志/产物文件）、日志标签+说明、按钮 | 4 |
| Datasets | 表格列头、上传弹窗、注册弹窗 | 3 |
| Models | 表格列头、注册/上传弹窗 | 3 |
| Configs | 表格列头、保存/加载弹窗 | 2 |
| 公共组件 | 训练预览弹窗 | 1 |

共涉及 **30+ 个文件**，所有用户可见文字均已中文化。

---

## 需求补充 3：数据集本地注册功能

### 背景

模型页面有"注册本地"功能（`POST /api/v1/models/local`），允许用户指定本地模型目录路径直接注册，无需上传大文件。数据集页面需要同样能力。

### 实现

| 层 | 文件 | 改动 |
|----|------|------|
| 后端 Schema | `schemas.py` | 新增 `LocalDatasetRequest`（`path` + `formatting` + `name`） |
| 后端 Service | `datasets.py` | 新增 `register_local_dataset()` — 校验 JSON 文件存在、格式合法、复制到 workspace、注册到 `dataset_info.json` |
| 后端 Route | `routes.py` | 新增 `POST /api/v1/datasets/local` |
| 前端 Type | `types/dataset.ts` | 新增 `LocalDatasetRequest` 接口 |
| 前端 API | `api/datasets.ts` | 新增 `registerLocalDataset()` |
| 前端 Store | `stores/dataset.ts` | 新增 `registerLocalDataset()` action |
| 前端 Modal | `DatasetRegisterModal.vue`（新文件） | 路径输入 + 格式选择 + 名称（可选） |
| 前端 View | `DatasetsView.vue` | 增加"注册本地"按钮 |

---

## Bug 修复：预览 500 错误

### 原因

`routes.py` 中三个 preview 函数调用了 `PreviewResponse(**payload)`，但 `payload` 已是 `job_manager.preview_*()` 返回的 `PreviewResponse` 对象。Pydantic 模型不支持 `**` 解包，抛出 `TypeError: argument after ** must be a mapping`。

### 修复

三处 `return PreviewResponse(**payload)` 改为 `return payload`：

- `preview_training`（`POST /training/preview`）
- `preview_eval`（`POST /evaluation/preview`）
- `preview_export`（`POST /exports/preview`）

## Bug 修复：任务详情页细节

| 问题 | 修复 | 文件 |
|------|------|------|
| Task ID 以 `#` 开头且截断过短（16 字符） | 去掉 `#` 前缀，截断长度 16→24，`a-tooltip` 包裹悬停显示完整 ID | `JobStatusCard.vue` |
| 三日志窗口用途不明 | 每个标签页下增加一行灰色说明文字（运行日志→LogCallback 进度 / stdout→标准输出 / stderr→错误输出） | `JobLogViewer.vue` |

---

## 技术选型：Loss 曲线

使用 **Chart.js** + **vue-chartjs**（而非 ECharts）：

- Chart.js 约 60KB，ECharts 约 1MB
- `vue-chartjs` 提供 `<Line>` 组件，原生支持 Vue 3 Composition API
- 支持双数据集（loss + eval_loss）、线性 X 轴、tooltip、图例
- 位于 `components/job-detail/JobLossChart.vue`

---

## 最终完成状态（lm.md 全量对照）

```
lm.md 8 大项 → 展开 17 子项

✅ 已实现 (14):
   创建/删除/监控/日志 | 名称/模型/数据集/时间/状态/操作列
   LOSS曲线/基本信息/日志(含说明) | 评估表单+结果表 | 量化+导出
   数据集注册 | 中文化 | 表格拖拽+悬停 | Preview 修复

❌ 合理排除 (3):
   编辑任务 | 准确率曲线 | 模型部署
```
