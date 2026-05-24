import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listConfigs, saveConfig as saveConfigApi, loadConfig as loadConfigApi } from '@/api/configs'
import type { ConfigInfo, ConfigSaveRequest } from '@/types/config'

export const useConfigStore = defineStore('config', () => {
  const configs = ref<ConfigInfo[]>([])
  const loading = ref(false)

  async function fetchConfigs() {
    loading.value = true
    try {
      configs.value = await listConfigs()
    } finally {
      loading.value = false
    }
  }

  async function saveConfig(request: ConfigSaveRequest): Promise<ConfigInfo> {
    const info = await saveConfigApi(request)
    await fetchConfigs()
    return info
  }

  async function loadConfig(name: string): Promise<{ name: string; kind: string; payload: Record<string, unknown> }> {
    return loadConfigApi(name)
  }

  return { configs, loading, fetchConfigs, saveConfig, loadConfig }
})
