<script setup lang="ts">
import { useResizableColumns } from '@/composables/useResizableColumns'
import type { ModelInfo } from '@/types/model'

defineProps<{
  models: ModelInfo[]
  loading: boolean
}>()

const { columns, scrollX } = useResizableColumns([
  { title: 'ID', dataIndex: 'id', key: 'id', width: 260 },
  { title: 'Name', dataIndex: 'name', key: 'name', width: 180 },
  { title: 'Source', dataIndex: 'source', key: 'source', width: 110 },
  { title: 'Template', dataIndex: 'template', key: 'template', width: 130 },
  { title: 'Description', dataIndex: 'description', key: 'description', width: 280 },
])
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="models"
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
      <template v-if="column.key === 'name'">
        <a-tooltip :title="record.name || record.id" placement="topLeft">
          <span class="cell-text cell-name">{{ record.name || record.id }}</span>
        </a-tooltip>
      </template>
      <template v-if="column.key === 'source'">
        <a-tag :color="record.source === 'recommended' ? 'blue' : record.source === 'local' ? 'orange' : 'green'">
          {{ record.source }}
        </a-tag>
      </template>
      <template v-if="column.key === 'template'">
        <code style="font-size: 12px;">{{ record.template }}</code>
      </template>
      <template v-if="column.key === 'description'">
        <a-tooltip :title="record.description || ''" placement="topLeft">
          <span class="cell-text cell-desc">{{ record.description || '-' }}</span>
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
.cell-name { max-width: 160px; }
.cell-desc { max-width: 260px; }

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
