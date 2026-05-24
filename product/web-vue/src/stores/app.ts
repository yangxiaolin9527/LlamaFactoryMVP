import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const sidebarCollapsed = ref(false)
  const globalLoading = ref(false)
  const globalError = ref<{ code: string; message: string } | null>(null)

  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  function setGlobalError(err: { code: string; message: string } | null) {
    globalError.value = err
  }

  function clearGlobalError() {
    globalError.value = null
  }

  return { sidebarCollapsed, globalLoading, globalError, toggleSidebar, setGlobalError, clearGlobalError }
})
