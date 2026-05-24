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
    <a-col :span="8">
      <a-form-item label="Freeze Trainable Layers">
        <a-input-number
          :value="model.freeze_trainable_layers"
          @update:value="(v: number | null) => update('freeze_trainable_layers', v)"
          :min="0" style="width: 100%;" placeholder="e.g. 2"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Trainable Modules">
        <a-input :value="model.freeze_trainable_modules" @update:value="(v: string | null) => update('freeze_trainable_modules', v)" placeholder="e.g. all, mlp" />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Extra Modules">
        <a-input :value="model.freeze_extra_modules" @update:value="(v: string | null) => update('freeze_extra_modules', v)" placeholder="Optional" />
      </a-form-item>
    </a-col>
  </a-row>

  <a-divider orientation="left" style="font-size: 13px;">Multimodal Freeze Options</a-divider>

  <a-row :gutter="[16, 16]">
    <a-col :span="8">
      <a-form-item label="Freeze Vision Tower">
        <a-select
          :value="model.freeze_vision_tower"
          @update:value="(v: boolean | null) => update('freeze_vision_tower', v)"
          allow-clear
          :options="[{ value: true, label: 'Yes' }, { value: false, label: 'No' }]"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Freeze MM Projector">
        <a-select
          :value="model.freeze_multi_modal_projector"
          @update:value="(v: boolean | null) => update('freeze_multi_modal_projector', v)"
          allow-clear
          :options="[{ value: true, label: 'Yes' }, { value: false, label: 'No' }]"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Freeze Language Model">
        <a-select
          :value="model.freeze_language_model"
          @update:value="(v: boolean | null) => update('freeze_language_model', v)"
          allow-clear
          :options="[{ value: true, label: 'Yes' }, { value: false, label: 'No' }]"
        />
      </a-form-item>
    </a-col>
  </a-row>
</template>
