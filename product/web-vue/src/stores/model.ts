import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listModels, registerLocalModel as registerLocalModelApi, uploadModel as uploadModelApi } from '@/api/models'
import type { ModelInfo } from '@/types/model'

export const useModelStore = defineStore('model', () => {
  const models = ref<ModelInfo[]>([])
  const loading = ref(false)

  async function fetchModels() {
    loading.value = true
    try {
      models.value = await listModels()
    } finally {
      loading.value = false
    }
  }

  async function registerLocalModel(path: string, template: string, name?: string): Promise<ModelInfo> {
    const model = await registerLocalModelApi({ path, template, name: name || null })
    await fetchModels()
    return model
  }

  async function uploadModel(file: File, template: string = 'qwen3_nothink'): Promise<ModelInfo> {
    const model = await uploadModelApi(file, template)
    await fetchModels()
    return model
  }

  return { models, loading, fetchModels, registerLocalModel, uploadModel }
})
