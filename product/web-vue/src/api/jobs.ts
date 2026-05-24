import client from './client'
import type { TaskStatus, MetricsResponse, LogsResponse, ArtifactInfo } from '@/types/job'

export function listJobs(): Promise<TaskStatus[]> {
  return client.get('/training/jobs')
}

export function getJob(taskId: string): Promise<TaskStatus> {
  return client.get(`/training/jobs/${taskId}`)
}

export function cancelJob(taskId: string): Promise<TaskStatus> {
  return client.post(`/training/jobs/${taskId}/cancel`)
}

export function deleteJob(taskId: string): Promise<{ task_id: string }> {
  return client.delete(`/training/jobs/${taskId}`)
}

export function getMetrics(taskId: string): Promise<MetricsResponse> {
  return client.get(`/training/jobs/${taskId}/metrics`)
}

export function getLogs(taskId: string, tail: number = 20000): Promise<LogsResponse> {
  return client.get(`/training/jobs/${taskId}/logs`, { params: { tail } })
}

export function getArtifacts(taskId: string): Promise<ArtifactInfo[]> {
  return client.get(`/training/jobs/${taskId}/artifacts`)
}

export function getArtifactUrl(taskId: string, artifactName: string): string {
  return `/api/v1/training/jobs/${taskId}/artifacts/${artifactName}`
}
