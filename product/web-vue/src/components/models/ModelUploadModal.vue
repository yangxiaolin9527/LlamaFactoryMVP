<script setup lang="ts">
import { ref } from 'vue'
import { useModelStore } from '@/stores/model'
import { message } from 'ant-design-vue'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  'uploaded': []
}>()

const modelStore = useModelStore()
const template = ref('qwen3_nothink')
const fileList = ref<File[]>([])
const uploading = ref(false)

function handleClose() {
  emit('update:visible', false)
  fileList.value = []
  template.value = 'qwen3_nothink'
}

async function handleUpload() {
  if (fileList.value.length === 0) {
    message.warning('Please select a .zip file')
    return
  }
  uploading.value = true
  try {
    await modelStore.uploadModel(fileList.value[0], template.value)
    emit('uploaded')
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || 'Failed to upload model')
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="Upload Model ZIP"
    @cancel="handleClose"
    @ok="handleUpload"
    :confirm-loading="uploading"
  >
    <a-form layout="vertical">
      <a-form-item label="Model ZIP File">
        <input
          type="file"
          accept=".zip,application/zip"
          @change="(e: Event) => {
            const input = e.target as HTMLInputElement
            if (input.files) fileList = Array.from(input.files)
          }"
        />
        <div style="font-size: 11px; color: #888; margin-top: 4px;">
          Must be a .zip containing a model directory with config.json.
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
    </a-form>
  </a-modal>
</template>
