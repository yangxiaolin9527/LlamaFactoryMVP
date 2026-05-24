# LLaMAFactory Vue3 前端 — 设计、架构与运行指南

> 本文档面向需要理解、维护或部署 `product/web-vue/` 前端代码的开发者。
> 建议先阅读 `product-mvp-file-by-file-guide.md` 了解后端 API 设计，再阅读本文档的前端架构部分。

---

## 1. 背景与目标

### 1.1 为什么要做 Vue3 前端

`product/web/` 中的 `index.html` 是一个零依赖的静态单页 HTML，它验证了 API 接口设计的合理性，但随着功能增长（训练/评估/导出三种任务、70+ 训练参数、实时监控、配置管理等），纯 HTML/CSS/JS 的维护成本急剧上升。

Vue3 前端的目标：

- **组件化**：将庞大的表单拆分为可独立维护的子组件。
- **类型安全**：TypeScript 与 Pydantic 后端 schema 对应，字段名拼写错误在编译期就能发现。
- **状态管理**：Pinia 集中管理 job、dataset、model 等状态，避免散落在 DOM 里的全局变量。
- **路由**：8 个独立页面，支持浏览器前进/后退/书签。
- **可扩展**：后续加 WebSocket 实时推送、加权限路由、加国际化都只需增量修改。

### 1.2 与旧前端的关系

| | `product/web/index.html` | `product/web-vue/` |
|---|---|---|
| 框架 | 无（原生 JS） | Vue 3 + TypeScript |
| 组件化 | 无 | 67 个 .ts/.vue 源文件 |
| 图表 | Canvas 手绘 | Chart.js + vue-chartjs |
| 状态 | DOM + localStorage | Pinia (6 个 store) |
| 路由 | 单页无路由 | Vue Router (8 条路由) |
| 构建 | 无需构建 | Vite 打包 |
| 位置 | `product/web/` | `product/web-vue/` |

两个前端完全独立，互不影响。后端通过 `web_dir()` 函数自动切换（优先使用 `web-vue/dist/` 如果存在）。

---

## 2. 技术栈与依赖

### 2.1 运行时依赖（前端）

| 包名 | 版本 | 用途 |
|------|------|------|
| `vue` | ^3.5 | 核心框架（Composition API + `<script setup>`） |
| `vue-router` | ^4.5 | SPA 客户端路由 |
| `pinia` | ^2.3 | 状态管理 |
| `ant-design-vue` | ^4.2 | UI 组件库（表格、表单、布局、标签等） |
| `@ant-design/icons-vue` | ^7.0 | 图标库 |
| `axios` | ^1.7 | HTTP 请求库 |
| `chart.js` | ^4.4 | 图表底层引擎 |
| `vue-chartjs` | ^5.3 | Chart.js 的 Vue 3 封装 |

### 2.2 开发依赖（仅构建时需要）

| 包名 | 版本 | 用途 |
|------|------|------|
| `vite` | ^6.0 | 构建工具 + 开发服务器 |
| `@vitejs/plugin-vue` | ^5.2 | Vite 的 Vue SFC 编译插件 |
| `typescript` | ~5.7 | 类型检查 |
| `vue-tsc` | ^2.2 | Vue + TypeScript 类型检查工具 |
| `@types/node` | ^22 | Node.js 类型定义 |

### 2.3 后端需要的额外依赖

当前的 `pyproject.toml` 已经包含所有后端依赖。Vue 前端的引入**不增加任何 Python 依赖**。

### 2.4 前端运行环境要求

- Node.js >= 18
- npm >= 9（或 pnpm/yarn）

---

## 3. 项目结构

```
product/web-vue/
  index.html                          # Vite 入口 HTML
  package.json                        # 依赖与脚本
  tsconfig.json                       # TypeScript 配置（src/）
  tsconfig.node.json                  # TypeScript 配置（vite.config.ts）
  vite.config.ts                      # Vite 构建 + 开发代理配置
  env.d.ts                            # 环境变量类型声明
  .env.development                    # 开发环境变量
  src/
    main.ts                           # 应用入口：挂载 Pinia/Router/Antd
    App.vue                           # 根组件：启动能力加载 + 全局轮询

    router/
      index.ts                        # 8 条路由，全部懒加载

    types/                            # TypeScript 类型（与后端 Pydantic 对应）
      api.ts                          # ApiResponse, ApiError
      capabilities.ts                 # CapabilityResponse
      training.ts                     # TrainingJobRequest（70+ 字段）+ 默认值工厂函数
      evaluation.ts                   # EvaluationJobRequest + 默认值工厂函数
      export.ts                       # ExportJobRequest + 默认值工厂函数
      job.ts                          # TaskStatus, MetricPoint, LogsResponse, ArtifactInfo, PreviewResponse
      dataset.ts                      # DatasetInfo
      model.ts                        # ModelInfo, LocalModelRequest
      config.ts                       # ConfigInfo, ConfigSaveRequest

    api/                              # HTTP API 封装层
      client.ts                       # Axios 实例 + 响应解包拦截器
      capabilities.ts                 # GET /capabilities
      datasets.ts                     # GET/POST /datasets
      models.ts                       # GET /models, POST /models/local, POST /models/upload
      jobs.ts                         # GET/POST/DELETE /training/jobs/*, GET metrics/logs/artifacts
      training.ts                     # POST /training/preview, POST /training/jobs
      evaluation.ts                   # POST /evaluation/preview, POST /evaluation/jobs
      export.ts                       # POST /exports/preview, POST /exports/jobs
      configs.ts                      # GET/POST /configs, GET /configs/{name}

    stores/                           # Pinia 状态管理
      app.ts                          # 全局 UI 状态（侧边栏、loading、error）
      capabilities.ts                 # 能力选项缓存（只请求一次）
      job.ts                          # 任务 CRUD + 5 秒轮询编排
      dataset.ts                      # 数据集列表 + 上传
      model.ts                        # 模型列表 + 注册/上传
      config.ts                       # 配置列表 + 保存/加载

    components/                       # 可复用组件
      layout/                         # 布局组件
        AppLayout.vue                 # 整体布局（侧边栏 + 顶栏 + 内容区）
        AppSidebar.vue                # 左侧导航菜单（7 项）
        AppHeader.vue                 # 顶栏（面包屑 + 任务状态指示）

      dashboard/                      # Dashboard 页
        StatusCards.vue               # 4 张统计卡片（活跃/成功/失败/总数）
        QuickActions.vue              # 3 张快捷操作卡片（训练/评估/导出）
        JobTable.vue                  # 任务表格（ID、类型、状态、进度、操作）

      training/                       # 训练页（最复杂的模块）
        TrainingForm.vue              # 主表单，组装所有子面板
        TrainingBasicSection.vue      # 基础配置：模型、数据集、stage、超参
        TrainingLoRASection.vue       # LoRA 参数（条件显示：finetuning_type=lora）
        TrainingRLHFSection.vue       # RLHF 参数（条件显示：stage in rm/ppo/dpo/kto）
        TrainingFreezeSection.vue     # Freeze 参数（条件显示：finetuning_type=freeze）
        TrainingGaLoreSection.vue     # GaLore/APOLLO/BAdam 高级优化器
        TrainingSwanLabSection.vue    # SwanLab 实验追踪
        TrainingDeepSpeedSection.vue  # DeepSpeed ZeRO 配置
        TrainingPreviewModal.vue      # 预览 YAML + 命令弹窗

      evaluation/                     # 评估页
        EvaluationForm.vue            # 评估表单

      export/                         # 导出页
        ExportForm.vue                # 导出表单

      job-detail/                     # 任务详情页
        JobStatusCard.vue             # 状态卡片行（ID、状态、类型、进度、step、loss、epoch）
        JobLossChart.vue              # Chart.js 损失曲线（loss + eval_loss）
        JobLogViewer.vue              # 三标签页日志查看器（running_log / stdout / stderr）
        JobArtifactList.vue           # 产物列表 + 下载链接

      datasets/                       # 数据集页
        DatasetList.vue               # 数据集表格
        DatasetUploadModal.vue        # 上传弹窗（格式选择 + 文件选择）

      models/                         # 模型页
        ModelList.vue                 # 模型表格
        ModelRegisterModal.vue        # 注册本地模型弹窗
        ModelUploadModal.vue          # 上传模型 ZIP 弹窗

      common/                         # 跨页面共享组件
        ConfigSaveModal.vue           # 保存配置弹窗
        ConfigLoadModal.vue           # 加载配置弹窗

      configs/                        # 配置页
        ConfigList.vue                # 已保存配置表格

    views/                            # 页面级组件（与路由一一对应）
      DashboardView.vue               # /
      TrainingView.vue                # /training
      EvaluationView.vue              # /evaluation
      ExportView.vue                  # /export
      JobDetailView.vue               # /jobs/:id
      DatasetsView.vue                # /datasets
      ModelsView.vue                  # /models
      ConfigsView.vue                 # /configs

    composables/                      # 组合式函数
      usePolling.ts                   # 通用轮询封装（setInterval + 清理）

    utils/                            # 工具函数
      format.ts                       # formatBytes, formatDuration, truncateId
      validators.ts                   # Ant Design 表单校验规则
```

---

## 4. 架构设计

### 4.1 数据流

```
浏览器事件
  ↓
View 组件（用户操作）
  ↓ 调用
Store Action（Pinia）
  ↓ 调用
API Module（类型化的 async 函数）
  ↓ HTTP
Axios Client（/api/v1, 拦截器解包 ApiResponse）
  ↓ HTTP
FastAPI 后端（product/api/）
  ↓
响应原路返回 ──→ Store State 更新 ──→ View 响应式渲染
```

### 4.2 API 响应解包

后端所有接口返回统一结构：

```json
{ "success": true, "data": {...}, "error": null }
```

Axios 响应拦截器在 `client.ts` 中自动解包：

- `success: true` → 直接返回 `data` 字段
- `success: false` 或存在 `error` → 抛出带 `code` 的 `Error`
- HTTP 422 → 提取字段级校验错误信息
- HTTP 4xx/5xx 且 `detail.error` 存在 → 提取嵌套错误

因此所有上层代码直接拿到业务数据，无需手动判断 `success` 字段。

### 4.3 路由设计

| 路径 | 页面 | 侧边栏图标 | 说明 |
|------|------|-----------|------|
| `/` | DashboardView | DashboardOutlined | 任务总览、快捷入口 |
| `/training` | TrainingView | ExperimentOutlined | 训练任务配置 |
| `/evaluation` | EvaluationView | AuditOutlined | 评估任务配置 |
| `/export` | ExportView | ExportOutlined | 模型导出配置 |
| `/jobs/:id` | JobDetailView | — | 任务详情（从表格链入） |
| `/datasets` | DatasetsView | DatabaseOutlined | 数据集管理 |
| `/models` | ModelsView | ClusterOutlined | 模型管理 |
| `/configs` | ConfigsView | SettingOutlined | 配置模板管理 |

所有路由使用懒加载 `() => import(...)`，首页只加载 Dashboard chunk。

末尾的 `/:pathMatch(.*)*` 将所有未匹配路径重定向到 `/`，支持 SPA 的 HTML5 History 模式。

### 4.4 状态管理（6 个 Pinia Store）

| Store | 职责 | 刷新策略 |
|-------|------|---------|
| `app` | 侧边栏折叠、全局 loading/error | 仅用户交互触发 |
| `capabilities` | 训练阶段、微调类型、模板列表等选项 | 应用启动时请求一次，永久缓存 |
| `job` | 任务列表、当前任务、metrics/logs/artifacts | 5 秒轮询 + 用户操作（创建/取消/删除） |
| `dataset` | 数据集列表 | 页面挂载时请求 + 上传成功后刷新 |
| `model` | 模型列表 | 页面挂载时请求 + 注册/上传成功后刷新 |
| `config` | 已保存配置列表 | 页面挂载时请求 + 保存后刷新 |

`currentJobId` 持久化到 `localStorage`，页面刷新后恢复用户选中的任务上下文。

### 4.5 条件表单渲染

TrainingForm 有 70+ 个字段，使用以下策略控制复杂度：

1. **折叠面板**：Ant Design `a-collapse` 将字段组织为 7 个面板：
   - Basic（默认展开）
   - LoRA / RLHF / Freeze（条件显示）
   - Advanced Optimizers / SwanLab / DeepSpeed（默认折叠）

2. **条件显示**：
   - `v-if="finetuning_type === 'lora'"` → 显示 LoRA 面板
   - `v-if="stage in [rm, ppo, dpo, kto]"` → 显示 RLHF 面板
   - `v-if="finetuning_type === 'freeze'"` → 显示 Freeze 面板

3. **开关驱动**：GaLore/APOLLO/BAdam/SwanLab 各自有独立的 `a-switch`，开关打开后才显示子字段。

### 4.6 轮询机制

`App.vue` 在 `onMounted` 时调用 `jobStore.startPolling(5000)`，在 `onUnmounted` 时调用 `stopPolling()`。

轮询内容：
- 每 5 秒拉取所有任务列表
- 如果 `currentJobId` 存在，同时拉取该任务的详情、metrics、logs、artifacts

错误处理：单个请求失败不影响轮询继续（`Promise.allSettled`），避免因一次网络错误停止自动刷新。

---

## 5. 构建与开发配置

### 5.1 Vite 配置要点

```typescript
// vite.config.ts 核心配置
server: {
  port: 5173,
  proxy: {
    '/api': { target: 'http://localhost:8000', changeOrigin: true },
    '/static': { target: 'http://localhost:8000', changeOrigin: true },
    '/openapi.json': { target: 'http://localhost:8000', changeOrigin: true },
  },
},
build: {
  outDir: 'dist',
  assetsDir: 'assets',
  sourcemap: false,
},
```

开发时，Vite dev server 在 `5173` 端口，自动将 `/api`、`/static`、`/openapi.json` 代理到后端的 `8000` 端口。前端开发者无需处理 CORS。

生产构建输出到 `product/web-vue/dist/`，由 FastAPI 直接托管。

### 5.2 TypeScript 配置

- 主配置 `tsconfig.json`：target ES2020, strict mode, `@/*` 路径别名指向 `src/`
- 子配置 `tsconfig.node.json`：仅覆盖 `vite.config.ts`，使用 `composite: true`
- `env.d.ts`：声明 `.vue` 文件和 `ImportMeta` 类型

---

## 6. 运行步骤

### 6.1 本地开发

**前置条件**：Node.js >= 18，后端已在 `localhost:8000` 运行。

```bash
# 1. 进入前端目录
cd product/web-vue

# 2. 安装依赖（仅首次）
npm install

# 3. 启动开发服务器
npm run dev

# 浏览器访问 http://localhost:5173
# Vite 自动将 /api 请求代理到 localhost:8000
```

热更新：修改 `.vue`/`.ts` 文件后浏览器自动刷新。

### 6.2 生产构建

```bash
cd product/web-vue

# 安装依赖（如果尚未安装）
npm install

# 构建生产版本
npm run build

# 产物在 dist/ 目录下
# dist/index.html
# dist/assets/*.js
# dist/assets/*.css
```

构建产物大小参考：

| Chunk | 大小（gzip） | 内容 |
|-------|------------|------|
| `index-*` | ~498 KB | Vue 3 + Ant Design Vue + Axios 等核心库 |
| `JobDetailView-*` | ~62 KB | Chart.js（仅任务详情页加载） |
| `TrainingView-*` | ~6 KB | 训练表单所有子组件 |
| 其他视图 | 1-3 KB | 轻量页面 |

### 6.3 使用生产构建启动服务

```bash
# 构建前端（如果还没有）
cd product/web-vue && npm run build

# 回到项目根目录，启动 FastAPI
cd ../..
uvicorn product.api.main:app --host 0.0.0.0 --port 8000

# 浏览器访问 http://localhost:8000
```

后端的 `web_dir()` 函数会自动检测 `product/web-vue/dist/` 是否存在，优先使用 Vue SPA；否则回退到 `product/web/`。

### 6.4 Docker 部署

当前 LLaMAFactory 的 Docker 镜像基于 `hiyouga/pytorch`，不包含 Node.js。要在 Docker 中使用 Vue 前端，有两种方案：

#### 方案 A：多阶段构建（推荐）

修改 `docker/docker-cuda/Dockerfile`，添加 Node.js 构建阶段：

```dockerfile
# ===== 阶段 1：构建前端 =====
FROM node:20-alpine AS frontend-builder
WORKDIR /app
COPY product/web-vue/package.json product/web-vue/package-lock.json ./
RUN npm ci
COPY product/web-vue/ ./
RUN npm run build

# ===== 阶段 2：构建后端（原 Dockerfile）=====
FROM hiyouga/pytorch:th2.6.0-cu124-flashattn2.7.4-cxx11abi0-devel
# ... 原有内容 ...

# 复制前端构建产物
COPY --from=frontend-builder /app/dist /app/product/web-vue/dist
```

#### 方案 B：宿主机挂载前端 dist

```bash
# 在宿主机上构建前端
cd product/web-vue && npm install && npm run build

# 启动 Docker 时挂载 dist 目录
docker run -it --gpus all \
  -p 8000:8000 \
  -v $(pwd)/product/web-vue/dist:/app/product/web-vue/dist \
  hiyouga/llamafactory:latest \
  uvicorn product.api.main:app --host 0.0.0.0 --port 8000
```

#### 方案 C：Nginx 反代（更生产化的做法）

```yaml
# docker-compose.yml 片段
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./product/web-vue/dist:/usr/share/nginx/html:ro
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro

  api:
    image: hiyouga/llamafactory:latest
    expose:
      - "8000"
    command: uvicorn product.api.main:app --host 0.0.0.0 --port 8000
```

Nginx 配置：
```nginx
server {
    listen 80;
    server_name _;

    # 前端静态文件
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;  # SPA fallback
    }

    # API 代理
    location /api/ {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

---

## 7. 后端适配说明

Vue 前端的引入对后端做了两处极小的修改，均向后兼容：

### 7.1 `product/api/routes.py` — `web_dir()` 函数

```python
def web_dir() -> Path:
    vue_dist = Path(__file__).resolve().parents[1] / "web-vue" / "dist"
    if vue_dist.is_dir():
        return vue_dist
    return Path(__file__).resolve().parents[1] / "web"
```

逻辑：优先检测 `web-vue/dist/` 是否存在，存在则使用 Vue SPA；否则回退到原 `web/` 静态页面。

### 7.2 `product/api/main.py` — SPA 回退路由

```python
@app.get("/{full_path:path}", include_in_schema=False)
async def spa_fallback(full_path: str):
    ...
    return FileResponse(index_path)
```

HTML5 History 模式下，用户直接访问 `/training` 或刷新页面时，后端需要返回 `index.html` 而非 404。该路由在所有 API 路由之后注册，不会拦截 `/api/v1/*` 和 `/static/*` 的请求。

### 7.3 不需要的修改

- 无需添加任何 Python 依赖
- 无需修改 `pyproject.toml`
- 无需修改数据库或文件结构
- 原有测试全部通过：`pytest product/api/tests -q`（25 passed）

---

## 8. API 接口对应关系

| 前端 Store | 前端 API Module | 后端 Route | HTTP Method |
|-----------|----------------|-----------|-------------|
| `capabilities` | `capabilities.ts` | `/api/v1/capabilities` | GET |
| `dataset` | `datasets.ts` | `/api/v1/datasets` | GET / POST |
| `model` | `models.ts` | `/api/v1/models`, `/models/local`, `/models/upload` | GET / POST |
| `job` (training) | `training.ts` | `/api/v1/training/preview`, `/training/jobs` | POST |
| `job` (eval) | `evaluation.ts` | `/api/v1/evaluation/preview`, `/evaluation/jobs` | POST |
| `job` (export) | `export.ts` | `/api/v1/exports/preview`, `/exports/jobs` | POST |
| `job` (list/detail) | `jobs.ts` | `/api/v1/training/jobs`, `/training/jobs/{id}` | GET |
| `job` (cancel/delete) | `jobs.ts` | `/api/v1/training/jobs/{id}/cancel`, `/training/jobs/{id}` | POST / DELETE |
| `job` (metrics/logs) | `jobs.ts` | `/api/v1/training/jobs/{id}/metrics`, `/{id}/logs` | GET |
| `job` (artifacts) | `jobs.ts` | `/api/v1/training/jobs/{id}/artifacts`, `/{artifacts}/{name}` | GET |
| `config` | `configs.ts` | `/api/v1/configs`, `/configs/{name}` | GET / POST |

---

## 9. 新增依赖清单

### 9.1 前端依赖（已记录于 `product/web-vue/package.json`）

```json
{
  "dependencies": {
    "ant-design-vue": "^4.2.6",
    "@ant-design/icons-vue": "^7.0.1",
    "axios": "^1.7.9",
    "chart.js": "^4.4.7",
    "pinia": "^2.3.0",
    "vue": "^3.5.13",
    "vue-chartjs": "^5.3.2",
    "vue-router": "^4.5.0"
  },
  "devDependencies": {
    "@types/node": "^22.10.5",
    "@vitejs/plugin-vue": "^5.2.1",
    "typescript": "~5.7.3",
    "vite": "^6.0.7",
    "vue-tsc": "^2.2.0"
  }
}
```

### 9.2 后端依赖（无新增）

当前 `pyproject.toml` + `requirements/` 已包含所有必要依赖：
- `fastapi`, `uvicorn`, `python-multipart`, `pydantic`, `pyyaml`

无需额外安装。

---

## 10. 注意事项

### 10.1 开发时

1. **必须先启动后端**：Vite dev server 假设 `localhost:8000` 上的 FastAPI 正在运行。如果后端未启动，所有 API 请求将返回 502。

2. **CORS**：后端已配置 `allow_origins=["*"]`，开发时无需额外处理。

3. **热更新范围**：修改 `.vue`/`.ts` 文件触发 HMR 热更新；修改 `vite.config.ts` 需要重启 dev server。

4. **端口冲突**：如果 `5173` 被占用，Vite 会自动尝试 `5174`、`5175`...

5. **TypeScript 类型检查**：`npm run build` 只运行 `vite build`，不运行 `vue-tsc`。如需要类型检查，手动运行 `npx vue-tsc -b`。当前有一个已知的 Axios 拦截器返回类型与 vue-tsc 严格检查的兼容性问题，不影响运行时。

### 10.2 生产部署时

1. **SPA 回退**：必须确保所有非 API 路径都返回 `index.html`。如果在 Nginx 后部署，需要 `try_files $uri $uri/ /index.html;` 配置。

2. **静态资源缓存**：Vite 构建产物使用内容哈希命名（如 `index-DfkMD5IL.js`），可以安全设置 `Cache-Control: max-age=31536000`。

3. **构建前清理**：`dist/` 目录不会自动清理旧版本文件。建议在 CI/CD 中执行 `rm -rf dist/ && npm run build`。

4. **Docker 镜像体积**：Node.js 和 npm 依赖仅用于构建阶段，运行阶段不需要。使用多阶段构建可以避免在最终镜像中包含 Node.js。

### 10.3 功能边界

1. **无用户认证**：当前 MVP 没有登录/鉴权，所有访客可以看到所有任务和文件。这是已知边界，后续阶段补上。

2. **单机任务队列**：后端 `JobManager` 同一时间只运行一个训练子进程。前端仅展示状态，不改变排队逻辑。

3. **无 WebSocket**：当前使用 5 秒 HTTP 轮询获取任务状态。`usePolling.ts` 封装了轮询逻辑，后续升级到 WebSocket 只需替换 composable 实现。

4. **不支持国际化**：当前所有标签为英文硬编码。Ant Design Vue 支持国际化配置，后续可通过 `vue-i18n` 添加多语言支持。

5. **Config 删除**：后端当前没有 `DELETE /api/v1/configs/{name}` 接口，因此前端的 "Delete" 按钮仅触发列表刷新，文件仍保留在磁盘上。

### 10.4 与旧前端共存

- 两个前端目录完全独立，互不影响。
- 如果 `product/web-vue/dist/` 存在，后端自动使用 Vue SPA。
- 要切换回旧前端，只需删除（或移动）`dist/` 目录，或注释掉 `web_dir()` 中的 Vue 优先逻辑。
- 旧的 `product/web/index.html` 保持不变，可随时作为回退方案。

---

## 11. 文件清单

前端项目共 **78 个文件**：

- **配置文件**：11 个（`package.json`, `tsconfig.json`, `vite.config.ts` 等）
- **TypeScript 源文件**：67 个（类型定义、API 模块、Store、路由、组件、视图、工具函数）

后端修改 **2 个文件**：
- `product/api/routes.py` — `web_dir()` 添加 Vue dist 检测
- `product/api/main.py` — 添加 SPA 回退路由

---

## 12. 验证清单

部署后验证以下功能是否正常：

- [ ] `npm run dev` — 开发服务器启动在 5173，代理工作正常
- [ ] `npm run build` — 生产构建成功，`dist/` 目录生成
- [ ] Dashboard — 任务表格显示、统计卡片正确
- [ ] Training — 折叠面板展开/收起、条件显示正确、Preview 弹窗工作
- [ ] Training — 创建任务后在 Dashboard 表格中可见
- [ ] Job Detail — 状态卡片、Loss 曲线、日志标签切换、产物下载
- [ ] Cancel / Delete — 取消运行中任务、删除已完成任务
- [ ] Evaluation — 表单提交创建评估任务
- [ ] Export — 表单提交创建导出任务
- [ ] Datasets — 列表显示、上传 Alpaca/ShareGPT 数据集
- [ ] Models — 列表显示、注册本地模型、上传模型 ZIP
- [ ] Configs — 保存配置、加载配置到表单
- [ ] 浏览器刷新 — 在非 `/` 路径刷新，页面正常显示（SPA fallback 工作）
- [ ] 响应式 — 缩小浏览器窗口，侧边栏折叠，表格横向滚动
