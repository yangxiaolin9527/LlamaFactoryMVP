<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useJobStore } from '@/stores/job'
import { truncateId, parseTaskCreatedAt } from '@/utils/format'
import { useResizableColumns } from '@/composables/useResizableColumns'
import type { JobStatus } from '@/types/job'

const router = useRouter()
const jobStore = useJobStore()

const evalJobs = computed(() =>
  jobStore.jobs.filter(j => j.job_type === 'eval')
)

const statusColor: Record<JobStatus, string> = {
  queued: 'orange',
  running: 'processing',
  succeeded: 'green',
  failed: 'red',
  cancelled: 'default',
}

const { columns, scrollX } = useResizableColumns([
  { title: '名称', key: 'name', width: 140 },
  { title: '任务ID', key: 'task_id', width: 200 },
  { title: '模型', key: 'model', width: 160 },
  { title: '数据集', key: 'dataset', width: 130 },
  { title: '状态', dataIndex: 'status', key: 'status', width: 100 },
  { title: '创建时间', key: 'created', width: 140 },
  { title: '消息', dataIndex: 'message', key: 'message', width: 160 },
  { title: '操作', key: 'actions', width: 120 },
])

function viewJob(taskId: string) {
  router.push(`/jobs/${taskId}`)
}
</script>

<template>
  <a-card title="历史评估任务" :bordered="false" style="margin-top: 16px;">
    <a-table
      :columns="columns"
      :data-source="evalJobs"
      :scroll="{ x: scrollX }"
      row-key="task_id"
      size="small"
      :pagination="{ pageSize: 10, showSizeChanger: false }"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'name'">
          <a-tooltip :title="record.name || record.task_id" placement="topLeft">
            <span class="cell-text cell-name">{{ record.name || '-' }}</span>
          </a-tooltip>
        </template>

        <template v-if="column.key === 'task_id'">
          <a-tooltip :title="record.task_id" placement="topLeft">
            <a-button type="link" @click="viewJob(record.task_id)" style="padding: 0;">
              {{ truncateId(record.task_id, 20) }}
            </a-button>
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

        <template v-if="column.key === 'status'">
          <a-tag :color="statusColor[record.status as JobStatus]">{{ record.status }}</a-tag>
        </template>

        <template v-if="column.key === 'created'">
          <span style="font-size: 12px; color: #888; white-space: nowrap;">
            {{ parseTaskCreatedAt(record.task_id) }}
          </span>
        </template>

        <template v-if="column.key === 'message'">
          <a-tooltip :title="record.message || ''" placement="topLeft">
            <span class="cell-text cell-message">{{ record.message || '-' }}</span>
          </a-tooltip>
        </template>

        <template v-if="column.key === 'actions'">
          <a-button size="small" type="link" @click="viewJob(record.task_id)">查看详情</a-button>
        </template>
      </template>

      <template #empty>
        <a-empty description="暂无评估任务" />
      </template>
    </a-table>
  </a-card>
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
