<script setup lang="ts">
import { ref } from 'vue'
import { useDatasetStore } from '@/stores/dataset'
import { message } from 'ant-design-vue'

const props = defineProps<{
  visible: boolean
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  'registered': []
}>()

const datasetStore = useDatasetStore()
const path = ref('')
const formatting = ref<'alpaca' | 'sharegpt'>('alpaca')
const name = ref('')
const registering = ref(false)

function handleClose() {
  emit('update:visible', false)
  path.value = ''
  formatting.value = 'alpaca'
  name.value = ''
}

async function handleRegister() {
  if (!path.value.trim()) {
    message.warning('请输入数据集文件路径')
    return
  }
  registering.value = true
  try {
    await datasetStore.registerLocalDataset(path.value.trim(), formatting.value, name.value.trim() || undefined)
    message.success('数据集已注册')
    emit('registered')
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || '注册数据集失败')
  } finally {
    registering.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="注册本地数据集"
    @cancel="handleClose"
    @ok="handleRegister"
    :confirm-loading="registering"
  >
    <a-form layout="vertical">
      <a-form-item label="文件路径" required>
        <a-input v-model:value="path" placeholder="/path/to/dataset.json" />
        <div style="font-size: 11px; color: #888; margin-top: 4px;">
          必须是本地已有的 .json 文件，内容需符合所选格式要求。
        </div>
      </a-form-item>
      <a-form-item label="数据格式">
        <a-select v-model:value="formatting" :options="[
          { value: 'alpaca', label: 'Alpaca（instruction/input/output）' },
          { value: 'sharegpt', label: 'ShareGPT（多轮对话）' },
        ]" />
      </a-form-item>
      <a-form-item label="名称（可选）">
        <a-input v-model:value="name" placeholder="自定义显示名称" />
      </a-form-item>
    </a-form>
  </a-modal>
</template>
