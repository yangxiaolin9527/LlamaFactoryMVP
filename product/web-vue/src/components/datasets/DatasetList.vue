<script setup lang="ts">
import type { DatasetInfo } from '@/types/dataset'

defineProps<{
  datasets: DatasetInfo[]
  loading: boolean
}>()

const columns = [
  { title: 'Name', dataIndex: 'id', key: 'id' },
  { title: 'Source', dataIndex: 'source', key: 'source', width: 100 },
  { title: 'Formatting', dataIndex: 'formatting', key: 'formatting', width: 100 },
  { title: 'File Name', dataIndex: 'file_name', key: 'file_name' },
  { title: 'Examples', dataIndex: 'example_count', key: 'example_count', width: 100 },
]
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="datasets"
    :loading="loading"
    row-key="id"
    size="small"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'source'">
        <a-tag :color="record.source === 'builtin' ? 'blue' : 'green'">{{ record.source }}</a-tag>
      </template>
      <template v-if="column.key === 'formatting'">
        <a-tag>{{ record.formatting }}</a-tag>
      </template>
    </template>
  </a-table>
</template>
