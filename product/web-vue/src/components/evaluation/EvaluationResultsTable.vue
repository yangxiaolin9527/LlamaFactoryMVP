<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useJobStore } from '@/stores/job'
import { truncateId, parseTaskCreatedAt } from '@/utils/format'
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

const columns = [
  { title: 'Name', key: 'name', width: 140 },
  { title: 'Task ID', key: 'task_id', width: 200 },
  { title: 'Status', dataIndex: 'status', key: 'status', width: 100 },
  { title: 'Created', key: 'created', width: 140 },
  { title: 'Message', dataIndex: 'message', key: 'message' },
  { title: 'Actions', key: 'actions', width: 120 },
]

function viewJob(taskId: string) {
  router.push(`/jobs/${taskId}`)
}
</script>

<template>
  <a-card title="Past Evaluation Jobs" :bordered="false" style="margin-top: 16px;">
    <a-table
      :columns="columns"
      :data-source="evalJobs"
      row-key="task_id"
      size="small"
      :pagination="{ pageSize: 10, showSizeChanger: false }"
    >
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'name'">
          <span>{{ record.name || '-' }}</span>
        </template>

        <template v-if="column.key === 'task_id'">
          <a-button type="link" @click="viewJob(record.task_id)" style="padding: 0;">
            {{ truncateId(record.task_id, 20) }}
          </a-button>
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
          <a-typography-text :ellipsis="{ tooltip: record.message }" style="max-width: 200px; display: inline-block;">
            {{ record.message || '-' }}
          </a-typography-text>
        </template>

        <template v-if="column.key === 'actions'">
          <a-button size="small" type="link" @click="viewJob(record.task_id)">View Details</a-button>
        </template>
      </template>

      <template #empty>
        <a-empty description="No evaluation jobs yet">
          <template #image>
            <span style="font-size: 32px;">📊</span>
          </template>
        </a-empty>
      </template>
    </a-table>
  </a-card>
</template>
