<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useJobStore } from '@/stores/job'
import { truncateId, parseTaskCreatedAt } from '@/utils/format'
import { useResizableColumns } from '@/composables/useResizableColumns'
import type { JobStatus, JobType } from '@/types/job'

const router = useRouter()
const jobStore = useJobStore()

const statusColor: Record<JobStatus, string> = {
  queued: 'orange',
  running: 'processing',
  succeeded: 'green',
  failed: 'red',
  cancelled: 'default',
}

const typeColor: Record<JobType, string> = {
  train: 'blue',
  eval: 'green',
  export: 'purple',
}

const typeLabel: Record<string, string> = {
  train: '训练',
  eval: '评估',
  export: '导出',
}

const statusLabel: Record<string, string> = {
  queued: '排队中',
  running: '运行中',
  succeeded: '已完成',
  failed: '失败',
  cancelled: '已取消',
}

const { columns, scrollX } = useResizableColumns([
  {
    title: '任务ID',
    dataIndex: 'task_id',
    key: 'task_id',
    width: 220,
  },
  {
    title: '名称',
    dataIndex: 'name',
    key: 'name',
    width: 140,
  },
  {
    title: '模型',
    dataIndex: 'model_name_or_path',
    key: 'model',
    width: 160,
  },
  {
    title: '数据集',
    dataIndex: 'dataset',
    key: 'dataset',
    width: 130,
  },
  {
    title: '类型',
    dataIndex: 'job_type',
    key: 'job_type',
    width: 80,
  },
  {
    title: '创建时间',
    key: 'created',
    width: 140,
  },
  {
    title: '状态',
    dataIndex: 'status',
    key: 'status',
    width: 100,
  },
  {
    title: '进度',
    key: 'progress',
    width: 150,
  },
  {
    title: '损失值',
    dataIndex: 'loss',
    key: 'loss',
    width: 80,
  },
  {
    title: '消息',
    dataIndex: 'message',
    key: 'message',
    width: 160,
  },
  {
    title: '操作',
    key: 'actions',
    width: 180,
  },
])

function viewJob(taskId: string) {
  router.push(`/jobs/${taskId}`)
}

async function handleCancel(taskId: string) {
  await jobStore.cancelJob(taskId)
}

async function handleDelete(taskId: string) {
  await jobStore.deleteJob(taskId)
}

function isTerminal(status: JobStatus): boolean {
  return ['succeeded', 'failed', 'cancelled'].includes(status)
}
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="jobStore.jobs"
    :loading="!jobStore.polling"
    :scroll="{ x: scrollX }"
    row-key="task_id"
    size="small"
    :pagination="{ pageSize: 20, showSizeChanger: false, showTotal: (total: number) => `共 ${total} 条` }"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'task_id'">
        <a-tooltip :title="record.task_id" placement="topLeft">
          <a-button type="link" @click="viewJob(record.task_id)" style="padding: 0;">
            {{ truncateId(record.task_id, 22) }}
          </a-button>
        </a-tooltip>
      </template>

      <template v-if="column.key === 'name'">
        <a-tooltip :title="record.name || record.task_id" placement="topLeft">
          <span class="cell-text cell-name">{{ record.name || '-' }}</span>
        </a-tooltip>
      </template>

      <template v-if="column.key === 'model'">
        <a-tooltip v-if="record.model_name_or_path" :title="record.model_name_or_path" placement="topLeft">
          <span class="cell-text cell-model">{{ record.model_name_or_path }}</span>
        </a-tooltip>
        <span v-else style="color: #ccc;">-</span>
      </template>

      <template v-if="column.key === 'dataset'">
        <a-tooltip v-if="record.dataset" :title="record.dataset" placement="topLeft">
          <span class="cell-text cell-dataset">{{ record.dataset }}</span>
        </a-tooltip>
        <span v-else style="color: #ccc;">-</span>
      </template>

      <template v-if="column.key === 'job_type'">
        <a-tag :color="typeColor[record.job_type as JobType]">{{ typeLabel[record.job_type] || record.job_type }}</a-tag>
      </template>

      <template v-if="column.key === 'created'">
        <span style="font-size: 12px; color: #888; white-space: nowrap;">
          {{ parseTaskCreatedAt(record.task_id) }}
        </span>
      </template>

      <template v-if="column.key === 'status'">
        <a-tag :color="statusColor[record.status as JobStatus]">{{ statusLabel[record.status] || record.status }}</a-tag>
      </template>

      <template v-if="column.key === 'progress'">
        <a-progress
          v-if="record.percentage != null"
          :percent="Math.round(record.percentage)"
          :size="20"
          :status="record.status === 'failed' ? 'exception' : record.status === 'succeeded' ? 'success' : 'active'"
        />
        <span v-else>-</span>
      </template>

      <template v-if="column.key === 'loss'">
        <span>{{ record.loss != null ? Number(record.loss).toFixed(4) : '-' }}</span>
      </template>

      <template v-if="column.key === 'message'">
        <a-tooltip :title="record.message || ''" placement="topLeft">
          <span class="cell-text cell-message">{{ record.message || '-' }}</span>
        </a-tooltip>
      </template>

      <template v-if="column.key === 'actions'">
        <a-space>
          <a-button size="small" type="link" @click="viewJob(record.task_id)">查看</a-button>
          <a-popconfirm
            v-if="['queued', 'running'].includes(record.status)"
            title="确定取消该任务？"
            @confirm="handleCancel(record.task_id)"
          >
            <a-button size="small" type="link" danger>取消</a-button>
          </a-popconfirm>
          <a-popconfirm
            v-if="isTerminal(record.status)"
            title="确定删除该任务？"
            @confirm="handleDelete(record.task_id)"
          >
            <a-button size="small" type="link" danger>删除</a-button>
          </a-popconfirm>
        </a-space>
      </template>
    </template>
  </a-table>
</template>

<style scoped>
.cell-text {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 12px;
}
.cell-name { max-width: 120px; }
.cell-model { max-width: 140px; }
.cell-dataset { max-width: 110px; }
.cell-message { max-width: 140px; }

:deep(.ant-table-thead > tr > th) {
  position: relative;
}
:deep(.ant-table-thead > tr > th)::after {
  content: '';
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 8px;
  cursor: col-resize;
  z-index: 1;
}
:deep(.ant-table-thead > tr > th:hover)::after {
  background: rgba(0, 0, 0, 0.06);
}
</style>
