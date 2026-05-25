<script setup lang="ts">
import { ref } from 'vue'
import { useDatasetStore } from '@/stores/dataset'
import { message } from 'ant-design-vue'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  'uploaded': []
}>()

const datasetStore = useDatasetStore()
const formatting = ref<'alpaca' | 'sharegpt'>('alpaca')
const fileList = ref<File[]>([])
const uploading = ref(false)

function handleClose() {
  emit('update:visible', false)
  fileList.value = []
}

async function handleUpload() {
  if (fileList.value.length === 0) {
    message.warning('请选择文件')
    return
  }
  uploading.value = true
  try {
    await datasetStore.uploadDataset(fileList.value[0], formatting.value)
    emit('uploaded')
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || '上传失败')
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="上传数据集"
    @cancel="handleClose"
    @ok="handleUpload"
    :confirm-loading="uploading"
  >
    <a-form layout="vertical">
      <a-form-item label="格式">
        <a-select v-model:value="formatting" :options="[
          { value: 'alpaca', label: 'Alpaca（instruction/input/output）' },
          { value: 'sharegpt', label: 'ShareGPT（多轮对话）' },
        ]" />
      </a-form-item>
      <a-form-item label="JSON 文件">
        <input
          type="file"
          accept=".json,application/json"
          @change="(e: Event) => {
            const input = e.target as HTMLInputElement
            if (input.files) fileList = Array.from(input.files)
          }"
        />
        <div style="font-size: 12px; color: #888; margin-top: 4px;">
          上传 .json 文件，Alpaca 格式需含 instruction/output 字段，ShareGPT 格式需含 human/gpt 对话. Alpaca format requires instruction/output fields. ShareGPT requires conversations with human/gpt messages.
        </div>
      </a-form-item>
    </a-form>
  </a-modal>
</template>
