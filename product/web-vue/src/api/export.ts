import client from './client'
import type { ExportJobRequest } from '@/types/export'
import type { TaskStatus, PreviewResponse } from '@/types/job'

export function previewExport(payload: ExportJobRequest): Promise<PreviewResponse> {
  return client.post('/exports/preview', payload)
}

export function createExportJob(payload: ExportJobRequest): Promise<TaskStatus> {
  return client.post('/exports/jobs', payload)
}
