import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listDatasets, uploadDataset as uploadDatasetApi } from '@/api/datasets'
import type { DatasetInfo } from '@/types/dataset'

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

  return { datasets, loading, fetchDatasets, uploadDataset }
})
