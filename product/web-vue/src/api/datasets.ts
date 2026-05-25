import client from './client'
import type { DatasetInfo, LocalDatasetRequest } from '@/types/dataset'

export function listDatasets(): Promise<DatasetInfo[]> {
  return client.get('/datasets')
}

export function uploadDataset(file: File, formatting: 'alpaca' | 'sharegpt' = 'alpaca'): Promise<DatasetInfo> {
  const form = new FormData()
  form.append('file', file)
  form.append('formatting', formatting)
  return client.post('/datasets', form)
}

export function registerLocalDataset(payload: LocalDatasetRequest): Promise<DatasetInfo> {
  return client.post('/datasets/local', payload)
}
