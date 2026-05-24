<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  DashboardOutlined,
  ExperimentOutlined,
  AuditOutlined,
  ExportOutlined,
  DatabaseOutlined,
  ClusterOutlined,
  SettingOutlined,
} from '@ant-design/icons-vue'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const appStore = useAppStore()

const menuItems = [
  { key: '/', icon: DashboardOutlined, label: 'Dashboard' },
  { key: '/training', icon: ExperimentOutlined, label: 'Training' },
  { key: '/evaluation', icon: AuditOutlined, label: 'Evaluation' },
  { key: '/export', icon: ExportOutlined, label: 'Export' },
  { key: '/datasets', icon: DatabaseOutlined, label: 'Datasets' },
  { key: '/models', icon: ClusterOutlined, label: 'Models' },
  { key: '/configs', icon: SettingOutlined, label: 'Configs' },
]

const selectedKeys = computed(() => [route.path])
</script>

<template>
  <a-menu
    theme="dark"
    mode="inline"
    :selectedKeys="selectedKeys"
  >
    <a-menu-item v-for="item in menuItems" :key="item.key">
      <router-link :to="item.key" style="color: inherit; text-decoration: none;">
        <component :is="item.icon" />
        <span>{{ item.label }}</span>
      </router-link>
    </a-menu-item>
  </a-menu>
</template>
