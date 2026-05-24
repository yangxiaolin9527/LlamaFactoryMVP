import client from './client'
import type { EvaluationJobRequest } from '@/types/evaluation'
import type { TaskStatus, PreviewResponse } from '@/types/job'

export function previewEvaluation(payload: EvaluationJobRequest): Promise<PreviewResponse> {
  return client.post('/evaluation/preview', payload)
}

export function createEvaluationJob(payload: EvaluationJobRequest): Promise<TaskStatus> {
  return client.post('/evaluation/jobs', payload)
}
