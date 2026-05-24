<script setup lang="ts">
import { ref } from 'vue'
import { useConfigStore } from '@/stores/config'
import { message } from 'ant-design-vue'

const props = defineProps<{
  visible: boolean
  kind: 'training' | 'evaluation' | 'export' | 'chat'
  payload: Record<string, unknown>
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
}>()

const configStore = useConfigStore()
const configName = ref('')
const saving = ref(false)

function handleClose() {
  emit('update:visible', false)
  configName.value = ''
}

async function handleSave() {
  const name = configName.value.trim()
  if (!name) {
    message.warning('Please enter a config name.')
    return
  }
  saving.value = true
  try {
    await configStore.saveConfig({ name, kind: props.kind, payload: props.payload })
    message.success(`Config "${name}" saved.`)
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || 'Failed to save config')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="Save Configuration"
    @cancel="handleClose"
    @ok="handleSave"
    :confirm-loading="saving"
  >
    <a-form layout="vertical">
      <a-form-item label="Config Name" required>
        <a-input v-model:value="configName" placeholder="my-sft-config" />
        <div style="font-size: 11px; color: #888; margin-top: 4px;">
          Letters, numbers, dots, hyphens, underscores only.
        </div>
      </a-form-item>
      <a-form-item label="Kind">
        <a-input :value="kind" disabled />
      </a-form-item>
    </a-form>
  </a-modal>
</template>
