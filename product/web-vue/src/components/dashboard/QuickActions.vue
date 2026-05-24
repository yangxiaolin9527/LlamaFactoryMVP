<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ExperimentOutlined, AuditOutlined, ExportOutlined } from '@ant-design/icons-vue'

const router = useRouter()

const actions = [
  { title: 'New Training Job', description: 'Configure and launch a training run', icon: ExperimentOutlined, path: '/training' },
  { title: 'New Evaluation', description: 'Evaluate a model on datasets', icon: AuditOutlined, path: '/evaluation' },
  { title: 'Export Model', description: 'Merge and export adapters', icon: ExportOutlined, path: '/export' },
]
</script>

<template>
  <a-row :gutter="16" style="margin-bottom: 16px;">
    <a-col :xs="24" :sm="8" v-for="action in actions" :key="action.path">
      <a-card hoverable @click="router.push(action.path)" :bordered="false" style="margin-bottom: 16px;">
        <a-flex align="center" gap="12">
          <component :is="action.icon" style="font-size: 24px; color: #1677ff;" />
          <div>
            <div style="font-weight: 650;">{{ action.title }}</div>
            <div style="font-size: 12px; color: #888;">{{ action.description }}</div>
          </div>
        </a-flex>
      </a-card>
    </a-col>
  </a-row>
</template>
