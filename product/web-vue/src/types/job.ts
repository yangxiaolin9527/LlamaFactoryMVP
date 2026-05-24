export type JobStatus = 'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled'

export type JobType = 'train' | 'eval' | 'export'

export interface TaskStatus {
  task_id: string
  job_type: JobType
  status: JobStatus
  name: string | null
  model_name_or_path: string | null
  dataset: string | null
  pid: number | null
  current_step: number | null
  total_steps: number | null
  percentage: number | null
  epoch: number | null
  loss: number | null
  message: string | null
}

export interface MetricPoint {
  step: number | null
  total_steps: number | null
  percentage: number | null
  epoch: number | null
  loss: number | null
  eval_loss: number | null
  learning_rate: number | null
  elapsed_time: string | null
  remaining_time: string | null
}

export interface MetricsResponse {
  points: MetricPoint[]
}

export interface LogsResponse {
  stdout: string
  stderr: string
  running_log: string
}

export interface ArtifactInfo {
  name: string
  size: number
  media_type: string
}

export interface PreviewResponse {
  job_type: JobType
  command: string
  yaml: string | null
  args: Record<string, unknown> | null
  warnings: string[]
}
