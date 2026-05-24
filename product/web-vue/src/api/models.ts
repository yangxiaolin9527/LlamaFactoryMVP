import client from './client'
import type { ModelInfo, LocalModelRequest } from '@/types/model'

export function listModels(): Promise<ModelInfo[]> {
  return client.get('/models')
}

export function registerLocalModel(payload: LocalModelRequest): Promise<ModelInfo> {
  return client.post('/models/local', payload)
}

export function uploadModel(file: File, template: string = 'qwen3_nothink'): Promise<ModelInfo> {
  const form = new FormData()
  form.append('file', file)
  form.append('template', template)
  return client.post('/models/upload', form)
}
