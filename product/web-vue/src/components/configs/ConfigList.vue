<script setup lang="ts">
import type { ConfigInfo } from '@/types/config'

defineProps<{
  configs: ConfigInfo[]
  loading: boolean
}>()

const emit = defineEmits<{
  'delete': [name: string]
}>()

const columns = [
  { title: 'Name', dataIndex: 'name', key: 'name' },
  { title: 'Kind', dataIndex: 'kind', key: 'kind', width: 120 },
  { title: 'Actions', key: 'actions', width: 100 },
]
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="configs"
    :loading="loading"
    row-key="name"
    size="small"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'kind'">
        <a-tag :color="record.kind === 'training' ? 'blue' : record.kind === 'evaluation' ? 'green' : 'purple'">
          {{ record.kind }}
        </a-tag>
      </template>
      <template v-if="column.key === 'actions'">
        <a-popconfirm title="Delete this config?" @confirm="emit('delete', record.name)">
          <a-button size="small" danger type="link">Delete</a-button>
        </a-popconfirm>
      </template>
    </template>
  </a-table>
</template>
