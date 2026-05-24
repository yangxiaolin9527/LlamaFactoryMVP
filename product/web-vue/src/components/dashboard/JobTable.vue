<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useJobStore } from '@/stores/job'
import { truncateId, parseTaskCreatedAt } from '@/utils/format'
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

const columns = [
  {
    title: 'Task ID',
    dataIndex: 'task_id',
    key: 'task_id',
    width: 220,
  },
  {
    title: 'Name',
    dataIndex: 'name',
    key: 'name',
    width: 140,
  },
  {
    title: 'Model',
    dataIndex: 'model_name_or_path',
    key: 'model',
    width: 160,
  },
  {
    title: 'Dataset',
    dataIndex: 'dataset',
    key: 'dataset',
    width: 130,
  },
  {
    title: 'Type',
    dataIndex: 'job_type',
    key: 'job_type',
    width: 80,
  },
  {
    title: 'Created',
    key: 'created',
    width: 140,
  },
  {
    title: 'Status',
    dataIndex: 'status',
    key: 'status',
    width: 100,
  },
  {
    title: 'Progress',
    key: 'progress',
    width: 150,
  },
  {
    title: 'Loss',
    dataIndex: 'loss',
    key: 'loss',
    width: 80,
  },
  {
    title: 'Message',
    dataIndex: 'message',
    key: 'message',
  },
  {
    title: 'Actions',
    key: 'actions',
    width: 180,
  },
]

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
    row-key="task_id"
    size="small"
    :pagination="{ pageSize: 20, showSizeChanger: false, showTotal: (total: number) => `${total} jobs` }"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'task_id'">
        <a-button type="link" @click="viewJob(record.task_id)" style="padding: 0;">
          {{ truncateId(record.task_id, 22) }}
        </a-button>
      </template>

      <template v-if="column.key === 'name'">
        <a-typography-text
          :ellipsis="{ tooltip: record.name || record.task_id }"
          style="max-width: 120px; display: inline-block;"
        >
          {{ record.name || '-' }}
        </a-typography-text>
      </template>

      <template v-if="column.key === 'model'">
        <a-typography-text
          v-if="record.model_name_or_path"
          :ellipsis="{ tooltip: record.model_name_or_path }"
          style="max-width: 140px; display: inline-block; font-size: 12px;"
        >
          {{ record.model_name_or_path }}
        </a-typography-text>
        <span v-else style="color: #ccc;">-</span>
      </template>

      <template v-if="column.key === 'dataset'">
        <a-typography-text
          v-if="record.dataset"
          :ellipsis="{ tooltip: record.dataset }"
          style="max-width: 110px; display: inline-block; font-size: 12px;"
        >
          {{ record.dataset }}
        </a-typography-text>
        <span v-else style="color: #ccc;">-</span>
      </template>

      <template v-if="column.key === 'job_type'">
        <a-tag :color="typeColor[record.job_type as JobType]">{{ record.job_type }}</a-tag>
      </template>

      <template v-if="column.key === 'created'">
        <span style="font-size: 12px; color: #888; white-space: nowrap;">
          {{ parseTaskCreatedAt(record.task_id) }}
        </span>
      </template>

      <template v-if="column.key === 'status'">
        <a-tag :color="statusColor[record.status as JobStatus]">{{ record.status }}</a-tag>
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
        <a-typography-text
          :ellipsis="{ tooltip: record.message }"
          style="max-width: 180px; display: inline-block;"
        >
          {{ record.message || '-' }}
        </a-typography-text>
      </template>

      <template v-if="column.key === 'actions'">
        <a-space>
          <a-button size="small" type="link" @click="viewJob(record.task_id)">View</a-button>
          <a-popconfirm
            v-if="['queued', 'running'].includes(record.status)"
            title="Cancel this job?"
            @confirm="handleCancel(record.task_id)"
          >
            <a-button size="small" type="link" danger>Cancel</a-button>
          </a-popconfirm>
          <a-popconfirm
            v-if="isTerminal(record.status)"
            title="Delete this job?"
            @confirm="handleDelete(record.task_id)"
          >
            <a-button size="small" type="link" danger>Delete</a-button>
          </a-popconfirm>
        </a-space>
      </template>
    </template>
  </a-table>
</template>
