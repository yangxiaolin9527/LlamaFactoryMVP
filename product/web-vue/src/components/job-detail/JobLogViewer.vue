<script setup lang="ts">
import type { LogsResponse } from '@/types/job'

defineProps<{
  logs: LogsResponse | null
}>()
</script>

<template>
  <a-tabs>
    <a-tab-pane key="running" tab="Running Log">
      <pre
        style="
          min-height: 200px;
          max-height: 400px;
          overflow: auto;
          margin: 0;
          background: #1a1a2e;
          color: #e0e0e0;
          padding: 12px;
          border-radius: 6px;
          font-size: 12px;
          line-height: 1.5;
          white-space: pre-wrap;
          word-break: break-all;
        "
      >{{ logs?.running_log || '(empty)' }}</pre>
    </a-tab-pane>
    <a-tab-pane key="stdout" tab="stdout">
      <pre
        style="
          min-height: 200px;
          max-height: 400px;
          overflow: auto;
          margin: 0;
          background: #1a1a2e;
          color: #e0e0e0;
          padding: 12px;
          border-radius: 6px;
          font-size: 12px;
          line-height: 1.5;
          white-space: pre-wrap;
          word-break: break-all;
        "
      >{{ logs?.stdout || '(empty)' }}</pre>
    </a-tab-pane>
    <a-tab-pane key="stderr" tab="stderr">
      <pre
        style="
          min-height: 200px;
          max-height: 400px;
          overflow: auto;
          margin: 0;
          background: #1a1a2e;
          color: #e0e0e0;
          padding: 12px;
          border-radius: 6px;
          font-size: 12px;
          line-height: 1.5;
          white-space: pre-wrap;
          word-break: break-all;
        "
      >{{ logs?.stderr || '(empty)' }}</pre>
    </a-tab-pane>
  </a-tabs>
</template>
