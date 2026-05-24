<script setup lang="ts">
import { computed } from 'vue'
import type { TaskStatus, JobStatus, JobType } from '@/types/job'
import { truncateId } from '@/utils/format'
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
  SyncOutlined,
} from '@ant-design/icons-vue'

const props = defineProps<{
  job: TaskStatus
}>()

const statusIcon = computed(() => {
  const icons: Record<JobStatus, unknown> = {
    queued: ClockCircleOutlined,
    running: SyncOutlined,
    succeeded: CheckCircleOutlined,
    failed: CloseCircleOutlined,
    cancelled: CloseCircleOutlined,
  }
  return icons[props.job.status]
})

const statusColor: Record<JobStatus, string> = {
  queued: '#fa8c16',
  running: '#1677ff',
  succeeded: '#52c41a',
  failed: '#ff4d4f',
  cancelled: '#999',
}

const typeLabel: Record<JobType, string> = {
  train: 'Training',
  eval: 'Evaluation',
  export: 'Export',
}
</script>

<template>
  <a-row :gutter="16">
    <a-col v-if="job.name" :xs="12" :sm="6">
      <a-card :bordered="false" style="margin-bottom: 8px;">
        <a-statistic title="Name" :value="job.name" />
      </a-card>
    </a-col>
    <a-col :xs="12" :sm="6">
      <a-card :bordered="false" style="margin-bottom: 8px;">
        <a-statistic title="Task ID" :value="truncateId(job.task_id, 16)">
          <template #prefix><span style="font-size: 12px; color: #888;">#</span></template>
        </a-statistic>
      </a-card>
    </a-col>
    <a-col :xs="12" :sm="6">
      <a-card :bordered="false" style="margin-bottom: 8px;">
        <a-statistic title="Status" :value="job.status" :value-style="{ color: statusColor[job.status] }">
          <template #prefix>
            <component :is="statusIcon" :spin="job.status === 'running'" :style="{ color: statusColor[job.status] }" />
          </template>
        </a-statistic>
      </a-card>
    </a-col>
    <a-col :xs="12" :sm="6">
      <a-card :bordered="false" style="margin-bottom: 8px;">
        <a-statistic title="Type" :value="typeLabel[job.job_type] || job.job_type" />
      </a-card>
    </a-col>
    <a-col :xs="12" :sm="6">
      <a-card :bordered="false" style="margin-bottom: 8px;">
        <a-statistic title="Progress" :value="job.percentage != null ? `${Math.round(job.percentage)}%` : '-'" />
      </a-card>
    </a-col>
  </a-row>

  <a-row :gutter="16" v-if="job.current_step != null || job.loss != null || job.epoch != null">
    <a-col :xs="8" :sm="4">
      <a-statistic title="Step" :value="job.total_steps ? `${job.current_step}/${job.total_steps}` : (job.current_step ?? '-')" />
    </a-col>
    <a-col :xs="8" :sm="4">
      <a-statistic title="Loss" :value="job.loss != null ? Number(job.loss).toFixed(4) : '-'" />
    </a-col>
    <a-col :xs="8" :sm="4">
      <a-statistic title="Epoch" :value="job.epoch != null ? Number(job.epoch).toFixed(2) : '-'" />
    </a-col>
  </a-row>

  <a-alert v-if="job.message" :message="job.message" :type="job.status === 'failed' ? 'error' : 'info'" show-icon style="margin-top: 8px;" />
</template>

