<script setup lang="ts">
import type { ModelInfo } from '@/types/model'

defineProps<{
  models: ModelInfo[]
  loading: boolean
}>()

const columns = [
  { title: 'ID', dataIndex: 'id', key: 'id' },
  { title: 'Name', dataIndex: 'name', key: 'name' },
  { title: 'Source', dataIndex: 'source', key: 'source', width: 110 },
  { title: 'Template', dataIndex: 'template', key: 'template', width: 130 },
  { title: 'Description', dataIndex: 'description', key: 'description' },
]
</script>

<template>
  <a-table
    :columns="columns"
    :data-source="models"
    :loading="loading"
    row-key="id"
    size="small"
  >
    <template #bodyCell="{ column, record }">
      <template v-if="column.key === 'source'">
        <a-tag :color="record.source === 'recommended' ? 'blue' : record.source === 'local' ? 'orange' : 'green'">
          {{ record.source }}
        </a-tag>
      </template>
      <template v-if="column.key === 'template'">
        <code style="font-size: 12px;">{{ record.template }}</code>
      </template>
    </template>
  </a-table>
</template>
