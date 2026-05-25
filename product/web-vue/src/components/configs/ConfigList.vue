<script setup lang="ts">
import { useResizableColumns } from '@/composables/useResizableColumns'
import type { ConfigInfo } from '@/types/config'

defineProps<{
  configs: ConfigInfo[]
  loading: boolean
}>()

const emit = defineEmits<{
  'delete': [name: string]
}>()

const { columns, scrollX } = useResizableColumns([
  { title: 'Name', dataIndex: 'name', key: 'name', width: 280 },
  { title: 'Kind', dataIndex: 'kind', key: 'kind', width: 120 },
  { title: 'Actions', key: 'actions', width: 100 },
])
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="configs"
    :loading="loading"
    :scroll="{ x: scrollX }"
    row-key="name"
    size="small"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'name'">
        <a-tooltip :title="record.name" placement="topLeft">
          <span class="cell-text cell-name">{{ record.name }}</span>
        </a-tooltip>
      </template>
      <template v-if="column.key === 'kind'">
        <a-tag :color="record.kind === 'training' ? 'blue' : record.kind === 'evaluation' ? 'green' : 'purple'">
          {{ record.kind }}
        </a-tag>
      </template>
      <template v-if="column.key === 'actions'">
        <a-popconfirm title="确定删除该配置？" @confirm="emit('delete', record.name)">
          <a-button size="small" danger type="link">删除</a-button>
        </a-popconfirm>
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
}
.cell-name { max-width: 260px; }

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
