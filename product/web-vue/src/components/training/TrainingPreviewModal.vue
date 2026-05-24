<script setup lang="ts">
import type { PreviewResponse } from '@/types/job'

const props = defineProps<{
  visible: boolean
  preview: PreviewResponse | null
  loading: boolean
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
}>()

function handleClose() {
  emit('update:visible', false)
}
</script>

<template>
  <a-modal
    :open="visible"
    title="Training Preview"
    @cancel="handleClose"
    :footer="null"
    width="800px"
  >
    <a-spin :spinning="loading">
      <div v-if="preview">
        <a-alert
          v-if="preview.warnings.length > 0"
          type="warning"
          :message="`${preview.warnings.length} warning(s)`"
          style="margin-bottom: 12px;"
        />
        <a-form-item label="Command">
          <a-input :value="preview.command" readonly style="font-family: monospace;" />
        </a-form-item>
        <a-form-item label="YAML" v-if="preview.yaml">
          <a-textarea
            :value="preview.yaml"
            :rows="20"
            readonly
            style="font-family: monospace; font-size: 12px;"
          />
        </a-form-item>
        <a-form-item label="Args" v-if="preview.args">
          <a-textarea
            :value="JSON.stringify(preview.args, null, 2)"
            :rows="10"
            readonly
            style="font-family: monospace; font-size: 12px;"
          />
        </a-form-item>
      </div>
      <a-empty v-else description="No preview available" />
    </a-spin>
  </a-modal>
</template>
