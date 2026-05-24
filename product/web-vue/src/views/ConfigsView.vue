<script setup lang="ts">
import { onMounted } from 'vue'
import { useConfigStore } from '@/stores/config'
import ConfigList from '@/components/configs/ConfigList.vue'

const configStore = useConfigStore()

onMounted(() => {
  configStore.fetchConfigs()
})

// Note: The API does not have DELETE /configs/{name} yet.
// For now, "delete" only refreshes the list.
// Future: add a backend DELETE endpoint.
function handleDelete(_name: string) {
  configStore.fetchConfigs()
}
</script>

<template>
  <a-card title="Saved Configurations" :bordered="false">
    <ConfigList :configs="configStore.configs" :loading="configStore.loading" @delete="handleDelete" />
  </a-card>
</template>
