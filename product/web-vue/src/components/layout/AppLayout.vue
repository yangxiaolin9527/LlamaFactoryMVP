<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import AppSidebar from './AppSidebar.vue'
import AppHeader from './AppHeader.vue'

const appStore = useAppStore()
</script>

<template>
  <a-layout style="min-height: 100vh;">
    <a-layout-sider
      v-model:collapsed="appStore.sidebarCollapsed"
      collapsible
      breakpoint="lg"
      theme="dark"
    >
      <div
        style="
          height: 48px;
          margin: 12px 16px;
          display: flex;
          align-items: center;
          justify-content: center;
          color: #fff;
          font-weight: 700;
          font-size: 16px;
          overflow: hidden;
          white-space: nowrap;
        "
      >
        <span v-if="!appStore.sidebarCollapsed">LLaMAFactory</span>
        <span v-else style="font-size: 18px;">🦙</span>
      </div>
      <AppSidebar />
    </a-layout-sider>
    <a-layout>
      <a-layout-header
        style="background: #fff; padding: 0; border-bottom: 1px solid #f0f0f0; height: 48px; line-height: 48px;"
      >
        <AppHeader />
      </a-layout-header>
      <a-layout-content style="margin: 16px; min-height: 280px;">
        <router-view />
      </a-layout-content>
    </a-layout>
  </a-layout>
</template>
