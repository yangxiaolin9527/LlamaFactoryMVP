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
  { key: '/', icon: DashboardOutlined, label: '仪表盘' },
  { key: '/training', icon: ExperimentOutlined, label: '训练' },
  { key: '/evaluation', icon: AuditOutlined, label: '评估' },
  { key: '/export', icon: ExportOutlined, label: '导出' },
  { key: '/datasets', icon: DatabaseOutlined, label: '数据集' },
  { key: '/models', icon: ClusterOutlined, label: '模型' },
  { key: '/configs', icon: SettingOutlined, label: '配置' },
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
