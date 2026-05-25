<script setup lang="ts">
import { useResizableColumns } from '@/composables/useResizableColumns'
import type { DatasetInfo } from '@/types/dataset'

defineProps<{
  datasets: DatasetInfo[]
  loading: boolean
}>()

const { columns, scrollX } = useResizableColumns([
  { title: 'Name', dataIndex: 'id', key: 'id', width: 260 },
  { title: 'Source', dataIndex: 'source', key: 'source', width: 100 },
  { title: 'Formatting', dataIndex: 'formatting', key: 'formatting', width: 100 },
  { title: 'File Name', dataIndex: 'file_name', key: 'file_name', width: 260 },
  { title: 'Examples', dataIndex: 'example_count', key: 'example_count', width: 100 },
])
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="datasets"
    :loading="loading"
    :scroll="{ x: scrollX }"
    row-key="id"
    size="small"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'id'">
        <a-tooltip :title="record.id" placement="topLeft">
          <span class="cell-text cell-id">{{ record.id }}</span>
        </a-tooltip>
      </template>
      <template v-if="column.key === 'source'">
        <a-tag :color="record.source === 'builtin' ? 'blue' : 'green'">{{ record.source }}</a-tag>
      </template>
      <template v-if="column.key === 'formatting'">
        <a-tag>{{ record.formatting }}</a-tag>
      </template>
      <template v-if="column.key === 'file_name'">
        <a-tooltip :title="record.file_name || ''" placement="topLeft">
          <span class="cell-text cell-file">{{ record.file_name || '-' }}</span>
        </a-tooltip>
      </template>
    </template>
  </a-table>
</template>

<style scoped>
.cell-text {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 12px;
}
.cell-id { max-width: 240px; }
.cell-file { max-width: 240px; }

:deep(.ant-table-thead > tr > th) {
  position: relative;
}
:deep(.ant-table-thead > tr > th)::after {
  content: '';
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 8px;
  cursor: col-resize;
  z-index: 1;
}
:deep(.ant-table-thead > tr > th:hover)::after {
  background: rgba(0, 0, 0, 0.06);
}
</style>
