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
    message.warning('请输入配置名称')
    return
  }
  saving.value = true
  try {
    await configStore.saveConfig({ name, kind: props.kind, payload: props.payload })
    message.success(`配置 "${name}" 已保存`)
    handleClose()
  } catch (e: unknown) {
    message.error((e as Error).message || '保存配置失败')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <a-modal
    :open="visible"
    title="保存配置"
    @cancel="handleClose"
    @ok="handleSave"
    :confirm-loading="saving"
  >
    <a-form layout="vertical">
      <a-form-item label="配置名称" required>
        <a-input v-model:value="configName" placeholder="例如 my-sft-config" />
        <div style="font-size: 11px; color: #888; margin-top: 4px;">
          只允许字母、数字、点、横线、下划线
        </div>
      </a-form-item>
      <a-form-item label="类型">
        <a-input :value="kind" disabled />
      </a-form-item>
    </a-form>
  </a-modal>
</template>
