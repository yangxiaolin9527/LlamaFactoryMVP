<script setup lang="ts">
import { computed } from 'vue'
import { useJobStore } from '@/stores/job'
import {
  RocketOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons-vue'

const jobStore = useJobStore()

const cards = computed(() => [
  { title: '活跃任务', value: jobStore.runningCount + jobStore.queuedCount, color: '#1677ff', icon: RocketOutlined },
  { title: '已完成', value: jobStore.succeededCount, color: '#52c41a', icon: CheckCircleOutlined },
  { title: '失败/已取消', value: jobStore.failedCount, color: '#ff4d4f', icon: CloseCircleOutlined },
  { title: '总任务数', value: jobStore.jobs.length, color: '#722ed1', icon: ClockCircleOutlined },
])
</script>

<template>
  <a-row :gutter="16">
    <a-col :xs="12" :sm="6" v-for="card in cards" :key="card.title">
      <a-card :bordered="false" style="margin-bottom: 16px;">
        <a-statistic :title="card.title" :value="card.value" :value-style="{ color: card.color }">
          <template #prefix>
            <component :is="card.icon" :style="{ color: card.color }" />
          </template>
        </a-statistic>
      </a-card>
    </a-col>
  </a-row>
</template>
