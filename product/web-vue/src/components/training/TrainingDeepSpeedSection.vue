<script setup lang="ts">
import type { TrainingJobRequest } from '@/types/training'

const props = defineProps<{
  model: TrainingJobRequest
}>()

const emit = defineEmits<{
  'update:model': [value: TrainingJobRequest]
}>()

function update<K extends keyof TrainingJobRequest>(key: K, value: TrainingJobRequest[K]) {
  emit('update:model', { ...props.model, [key]: value })
}
</script>

<template>
  <a-row :gutter="[16, 16]">
    <a-col :span="12">
      <a-form-item label="DeepSpeed Stage">
        <a-select
          :value="model.ds_stage"
          @update:value="(v: string) => update('ds_stage', v as 'none' | '2' | '3')"
          :options="[
            { value: 'none', label: 'None' },
            { value: '2', label: 'ZeRO-2' },
            { value: '3', label: 'ZeRO-3' },
          ]"
        />
      </a-form-item>
    </a-col>
    <a-col :span="12" v-if="model.ds_stage !== 'none'">
      <a-form-item label="CPU Offload">
        <a-switch :checked="model.ds_offload" @update:checked="(v: boolean) => update('ds_offload', v)" />
      </a-form-item>
    </a-col>
  </a-row>
</template>
