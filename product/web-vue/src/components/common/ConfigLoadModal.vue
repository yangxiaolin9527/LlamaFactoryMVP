<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useConfigStore } from '@/stores/config'
import { message } from 'ant-design-vue'

const props = defineProps<{
  visible: boolean
  kind: string
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  'loaded': [payload: Record<string, unknown>]
}>()

const configStore = useConfigStore()
const loading = ref(false)

onMounted(() => {
  if (props.visible) {
    configStore.fetchConfigs()
  }
})

function handleClose() {
  emit('update:visible', false)
}

async function handleLoad(name: string) {
  loading.value = true
  try {
    const config = await configStore.loadConfig(name)
    emit('loaded', config.payload)
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || 'Failed to load config')
  } finally {
    loading.value = false
  }
}

const filteredConfigs = () => configStore.configs.filter(c => c.kind === props.kind)
</script>

<template>
  <a-modal
    :open="visible"
    title="Load Configuration"
    @cancel="handleClose"
    :footer="null"
  >
    <a-list
      :data-source="configStore.configs.filter(c => c.kind === kind)"
      :loading="configStore.loading"
    >
      <template #renderItem="{ item }">
        <a-list-item>
          <a-list-item-meta :title="item.name" :description="item.kind" />
          <template #actions>
            <a-button size="small" type="primary" @click="handleLoad(item.name)" :loading="loading">
              Load
            </a-button>
          </template>
        </a-list-item>
      </template>
      <template #empty>
        <a-empty description="No saved configs" />
      </template>
    </a-list>
  </a-modal>
</template>
