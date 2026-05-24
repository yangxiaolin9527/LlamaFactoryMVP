export function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(1024))
  return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${units[i]}`
}

export function formatDuration(seconds: number): string {
  if (!seconds || seconds <= 0) return '-'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  if (h > 0) return `${h}h ${m}m ${s}s`
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

export function truncateId(id: string, maxLen: number = 24): string {
  if (!id) return ''
  if (id.length <= maxLen) return id
  return id.slice(0, maxLen - 3) + '...'
}

/**
 * Parse created-at timestamp from task_id.
 * task_id format: job_YYYYMMDD_HHMMSS_<random>
 * Returns formatted string like "2026-05-23 14:30:00", or "-" if unparseable.
 */
export function parseTaskCreatedAt(taskId: string): string {
  const match = taskId.match(/^job_(\d{8})_(\d{6})_/)
  if (!match) return '-'
  const date = match[1]  // 20260523
  const time = match[2]  // 143000
  return `${date.slice(0, 4)}-${date.slice(4, 6)}-${date.slice(6, 8)} ${time.slice(0, 2)}:${time.slice(2, 4)}:${time.slice(4, 6)}`
}
