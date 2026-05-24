<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import { useCapabilitiesStore } from '@/stores/capabilities'
import { useJobStore } from '@/stores/job'
import AppLayout from '@/components/layout/AppLayout.vue'

const capabilitiesStore = useCapabilitiesStore()
const jobStore = useJobStore()

onMounted(() => {
  capabilitiesStore.fetchCapabilities()
  jobStore.startPolling()
})

onUnmounted(() => {
  jobStore.stopPolling()
})
</script>

<template>
  <AppLayout />
</template>
