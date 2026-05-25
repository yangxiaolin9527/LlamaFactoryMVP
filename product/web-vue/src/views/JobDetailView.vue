<script setup lang="ts">
import { onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useJobStore } from '@/stores/job'
import { message } from 'ant-design-vue'
import JobStatusCard from '@/components/job-detail/JobStatusCard.vue'
import JobLossChart from '@/components/job-detail/JobLossChart.vue'
import JobLogViewer from '@/components/job-detail/JobLogViewer.vue'
import JobArtifactList from '@/components/job-detail/JobArtifactList.vue'

const route = useRoute()
const jobStore = useJobStore()

const taskId = route.params.id as string

async function loadData() {
  try {
    jobStore.selectJob(taskId)
    await jobStore.refreshCurrentJob()
  } catch (e: unknown) {
    message.error((e as Error).message || 'Failed to load job')
  }
}

onMounted(loadData)

watch(() => route.params.id, (newId) => {
  if (newId) loadData()
})
</script>

<template>
  <div v-if="jobStore.currentJob">
    <JobStatusCard :job="jobStore.currentJob" style="margin-bottom: 16px;" />

    <a-row :gutter="16">
      <a-col :span="24">
        <a-card title="损失曲线" :bordered="false" style="margin-bottom: 16px;">
          <JobLossChart :points="jobStore.metrics" />
        </a-card>
      </a-col>
    </a-row>

    <a-row :gutter="16">
      <a-col :span="14">
        <a-card title="运行日志" :bordered="false" style="margin-bottom: 16px;">
          <JobLogViewer :logs="jobStore.logs" />
        </a-card>
      </a-col>
      <a-col :span="10">
        <a-card title="产物文件" :bordered="false" style="margin-bottom: 16px;">
          <JobArtifactList :task-id="taskId" :artifacts="jobStore.artifacts" />
        </a-card>
      </a-col>
    </a-row>

    <a-space style="margin-top: 8px;">
      <a-button
        v-if="['queued', 'running'].includes(jobStore.currentJob.status)"
        danger
        @click="async () => { await jobStore.cancelJob(taskId); message.info('已取消'); }"
      >
        取消任务
      </a-button>
      <a-button
        v-if="['succeeded', 'failed', 'cancelled'].includes(jobStore.currentJob.status)"
        danger
        @click="async () => { await jobStore.deleteJob(taskId); message.info('已删除'); }"
      >
        删除任务
      </a-button>
    </a-space>
  </div>

  <a-card v-else :bordered="false">
    <a-empty description="正在加载任务详情..." />
  </a-card>
</template>
