<script setup lang="ts">
import { computed, h } from 'vue'
import { useRoute } from 'vue-router'
import { useJobStore } from '@/stores/job'
import { MenuFoldOutlined, MenuUnfoldOutlined } from '@ant-design/icons-vue'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const jobStore = useJobStore()
const appStore = useAppStore()

const pageTitle = computed(() => route.meta.title || 'LLaMAFactory')

const collapseIcon = computed(() =>
  h(appStore.sidebarCollapsed ? MenuUnfoldOutlined : MenuFoldOutlined)
)

const statusTag = computed(() => {
  if (jobStore.runningCount > 0) return { text: `Running: ${jobStore.runningCount}`, color: 'processing' as const }
  if (jobStore.queuedCount > 0) return { text: `Queued: ${jobStore.queuedCount}`, color: 'warning' as const }
  return null
})
</script>

<template>
  <a-flex align="center" justify="space-between" style="height: 100%; padding: 0 16px;">
    <a-flex align="center" gap="12">
      <a-button
        type="text"
        :icon="collapseIcon"
        @click="appStore.toggleSidebar()"
      />
      <a-breadcrumb>
        <a-breadcrumb-item>
          <router-link to="/">Home</router-link>
        </a-breadcrumb-item>
        <a-breadcrumb-item v-if="pageTitle !== 'Dashboard'">{{ pageTitle }}</a-breadcrumb-item>
      </a-breadcrumb>
    </a-flex>
    <a-flex align="center" gap="12">
      <a-tag v-if="statusTag" :color="statusTag.color" style="margin: 0;">{{ statusTag.text }}</a-tag>
      <span style="font-weight: 650;">LLaMAFactory Platform</span>
    </a-flex>
  </a-flex>
</template>
