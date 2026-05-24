<script setup lang="ts">
import { ref } from 'vue'
import { useModelStore } from '@/stores/model'
import { message } from 'ant-design-vue'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  'registered': []
}>()

const modelStore = useModelStore()
const path = ref('')
const template = ref('qwen3_nothink')
const name = ref('')
const registering = ref(false)

function handleClose() {
  emit('update:visible', false)
  path.value = ''
  template.value = 'qwen3_nothink'
  name.value = ''
}

async function handleRegister() {
  if (!path.value.trim()) {
    message.warning('Please enter a model path.')
    return
  }
  registering.value = true
  try {
    await modelStore.registerLocalModel(path.value.trim(), template.value, name.value.trim() || undefined)
    emit('registered')
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || 'Failed to register model')
  } finally {
    registering.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="Register Local Model"
    @cancel="handleClose"
    @ok="handleRegister"
    :confirm-loading="registering"
  >
    <a-form layout="vertical">
      <a-form-item label="Model Path" required>
        <a-input v-model:value="path" placeholder="/absolute/path/to/model" />
        <div style="font-size: 11px; color: #888; margin-top: 4px;">
          Directory must contain config.json.
        </div>
      </a-form-item>
      <a-form-item label="Template">
        <a-select v-model:value="template" :options="[
          { value: 'qwen3_nothink', label: 'qwen3_nothink' },
          { value: 'qwen', label: 'qwen' },
          { value: 'llama3', label: 'llama3' },
          { value: 'default', label: 'default' },
        ]" />
      </a-form-item>
      <a-form-item label="Name (optional)">
        <a-input v-model:value="name" placeholder="Custom display name" />
      </a-form-item>
    </a-form>
  </a-modal>
</template>
