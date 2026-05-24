import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  listJobs, getJob, cancelJob as cancelJobApi, deleteJob as deleteJobApi,
  getMetrics, getLogs, getArtifacts,
} from '@/api/jobs'
import { createTrainingJob as createTrainingJobApi } from '@/api/training'
import { createEvaluationJob as createEvaluationJobApi } from '@/api/evaluation'
import { createExportJob as createExportJobApi } from '@/api/export'
import type { TaskStatus, MetricPoint, LogsResponse, ArtifactInfo } from '@/types/job'
import type { TrainingJobRequest } from '@/types/training'
import type { EvaluationJobRequest } from '@/types/evaluation'
import type { ExportJobRequest } from '@/types/export'

export const useJobStore = defineStore('job', () => {
  const jobs = ref<TaskStatus[]>([])
  const currentJobId = ref<string | null>(localStorage.getItem('currentJobId'))
  const currentJob = ref<TaskStatus | null>(null)
  const metrics = ref<MetricPoint[]>([])
  const logs = ref<LogsResponse | null>(null)
  const artifacts = ref<ArtifactInfo[]>([])
  const loading = ref(false)
  const polling = ref(false)

  let _pollTimer: ReturnType<typeof setInterval> | null = null

  const runningCount = computed(() => jobs.value.filter(j => j.status === 'running').length)
  const queuedCount = computed(() => jobs.value.filter(j => j.status === 'queued').length)
  const succeededCount = computed(() => jobs.value.filter(j => j.status === 'succeeded').length)
  const failedCount = computed(() => jobs.value.filter(j => j.status === 'failed' || j.status === 'cancelled').length)

  async function fetchJobs() {
    jobs.value = await listJobs()
  }

  async function fetchJobDetail(taskId: string) {
    currentJob.value = await getJob(taskId)
  }

  async function fetchMetrics(taskId: string) {
    const data = await getMetrics(taskId)
    metrics.value = data.points || []
  }

  async function fetchLogs(taskId: string) {
    logs.value = await getLogs(taskId)
  }

  async function fetchArtifacts(taskId: string) {
    artifacts.value = await getArtifacts(taskId)
  }

  function selectJob(taskId: string) {
    currentJobId.value = taskId
    localStorage.setItem('currentJobId', taskId)
  }

  async function createTrainingJob(payload: TrainingJobRequest): Promise<TaskStatus> {
    const status = await createTrainingJobApi(payload)
    await fetchJobs()
    return status
  }

  async function createEvaluationJob(payload: EvaluationJobRequest): Promise<TaskStatus> {
    const status = await createEvaluationJobApi(payload)
    await fetchJobs()
    return status
  }

  async function createExportJob(payload: ExportJobRequest): Promise<TaskStatus> {
    const status = await createExportJobApi(payload)
    await fetchJobs()
    return status
  }

  async function cancelJob(taskId: string) {
    await cancelJobApi(taskId)
    await fetchJobs()
  }

  async function deleteJob(taskId: string) {
    await deleteJobApi(taskId)
    if (currentJobId.value === taskId) {
      currentJobId.value = null
      localStorage.removeItem('currentJobId')
    }
    await fetchJobs()
  }

  async function refreshCurrentJob() {
    if (!currentJobId.value) return
    await Promise.allSettled([
      fetchJobDetail(currentJobId.value),
      fetchMetrics(currentJobId.value),
      fetchLogs(currentJobId.value),
      fetchArtifacts(currentJobId.value),
    ])
  }

  async function poll() {
    await fetchJobs()
    if (currentJobId.value) {
      await refreshCurrentJob()
    }
  }

  function startPolling(intervalMs: number = 5000) {
    if (polling.value) return
    polling.value = true
    poll()
    _pollTimer = setInterval(poll, intervalMs)
  }

  function stopPolling() {
    polling.value = false
    if (_pollTimer) {
      clearInterval(_pollTimer)
      _pollTimer = null
    }
  }

  return {
    jobs, currentJobId, currentJob, metrics, logs, artifacts, loading, polling,
    runningCount, queuedCount, succeededCount, failedCount,
    fetchJobs, fetchJobDetail, fetchMetrics, fetchLogs, fetchArtifacts,
    selectJob, createTrainingJob, createEvaluationJob, createExportJob,
    cancelJob, deleteJob, refreshCurrentJob,
    startPolling, stopPolling,
  }
})
