import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listDatasets, uploadDataset as uploadDatasetApi, registerLocalDataset as registerLocalDatasetApi } from '@/api/datasets'
import type { DatasetInfo, LocalDatasetRequest } from '@/types/dataset'

export const useDatasetStore = defineStore('dataset', () => {
  const datasets = ref<DatasetInfo[]>([])
  const loading = ref(false)

  async function fetchDatasets() {
    loading.value = true
    try {
      datasets.value = await listDatasets()
    } finally {
      loading.value = false
    }
  }

  async function uploadDataset(file: File, formatting: 'alpaca' | 'sharegpt' = 'alpaca'): Promise<DatasetInfo> {
    const dataset = await uploadDatasetApi(file, formatting)
    await fetchDatasets()
    return dataset
  }

  async function registerLocalDataset(path: string, formatting: 'alpaca' | 'sharegpt' = 'alpaca', name?: string): Promise<DatasetInfo> {
    const dataset = await registerLocalDatasetApi({ path, formatting, name: name || null })
    await fetchDatasets()
    return dataset
  }

  return { datasets, loading, fetchDatasets, uploadDataset, registerLocalDataset }
})
