<script setup lang="ts">
import type { LogsResponse } from '@/types/job'

defineProps<{
  logs: LogsResponse | null
}>()

const preStyle = {
  minHeight: '200px',
  maxHeight: '400px',
  overflow: 'auto',
  margin: '0',
  background: '#1a1a2e',
  color: '#e0e0e0',
  padding: '12px',
  borderRadius: '6px',
  fontSize: '12px',
  lineHeight: '1.5',
  whiteSpace: 'pre-wrap',
  wordBreak: 'break-all',
} as const
</script>

<template>
  <a-tabs>
    <a-tab-pane key="running" tab="运行日志">
      <div style="font-size: 12px; color: #888; margin-bottom: 6px;">
        LLaMAFactory 训练过程中的进度日志（step / loss / epoch），由 LogCallback 写入
      </div>
      <pre :style="preStyle">{{ logs?.running_log || '（空）' }}</pre>
    </a-tab-pane>
    <a-tab-pane key="stdout" tab="stdout">
      <div style="font-size: 12px; color: #888; margin-bottom: 6px;">
        训练子进程的标准输出（Python print、tqdm 进度条等）
      </div>
      <pre :style="preStyle">{{ logs?.stdout || '（空）' }}</pre>
    </a-tab-pane>
    <a-tab-pane key="stderr" tab="stderr">
      <div style="font-size: 12px; color: #888; margin-bottom: 6px;">
        训练子进程的标准错误输出（traceback 错误、warning 警告、transformers 内部日志）
      </div>
      <pre :style="preStyle">{{ logs?.stderr || '（空）' }}</pre>
    </a-tab-pane>
  </a-tabs>
</template>
