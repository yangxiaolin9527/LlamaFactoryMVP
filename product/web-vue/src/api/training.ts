import client from './client'
import type { TrainingJobRequest } from '@/types/training'
import type { TaskStatus, PreviewResponse } from '@/types/job'

export function previewTraining(payload: TrainingJobRequest): Promise<PreviewResponse> {
  return client.post('/training/preview', payload)
}

export function createTrainingJob(payload: TrainingJobRequest): Promise<TaskStatus> {
  return client.post('/training/jobs', payload)
}
