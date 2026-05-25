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
    message.warning('请输入模型路径')
    return
  }
  registering.value = true
  try {
    await modelStore.registerLocalModel(path.value.trim(), template.value, name.value.trim() || undefined)
    emit('registered')
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || '注册模型失败')
  } finally {
    registering.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="注册本地模型"
    @cancel="handleClose"
    @ok="handleRegister"
    :confirm-loading="registering"
  >
    <a-form layout="vertical">
      <a-form-item label="模型路径" required>
        <a-input v-model:value="path" placeholder="/absolute/path/to/model（目录需含 config.json）" />
        <div style="font-size: 11px; color: #888; margin-top: 4px;">
          目录必须包含 config.json 文件
        </div>
      </a-form-item>
      <a-form-item label="对话模板">
        <a-select v-model:value="template" :options="[
          { value: 'qwen3_nothink', label: 'qwen3_nothink' },
          { value: 'qwen', label: 'qwen' },
          { value: 'llama3', label: 'llama3' },
          { value: 'default', label: 'default' },
        ]" />
      </a-form-item>
      <a-form-item label="名称（可选）">
        <a-input v-model:value="name" placeholder="自定义显示名称" />
      </a-form-item>
    </a-form>
  </a-modal>
</template>
