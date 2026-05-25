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
      <a-form-item label="可训练层数">
        <a-input-number :value="model.freeze_trainable_layers" @update:value="(v: number | null) => update('freeze_trainable_layers', v)" :min="0" style="width: 100%;" placeholder="如: 2" />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="可训练模块">
        <a-input :value="model.freeze_trainable_modules" @update:value="(v: string | null) => update('freeze_trainable_modules', v)" placeholder="如: all, mlp" />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="额外模块">
        <a-input :value="model.freeze_extra_modules" @update:value="(v: string | null) => update('freeze_extra_modules', v)" placeholder="可选" />
      </a-form-item>
    </a-col>
  </a-row>

  <a-divider orientation="left" style="font-size: 13px;">多模态冻结选项</a-divider>

  <a-row :gutter="[16, 16]">
    <a-col :span="8">
      <a-form-item label="冻结视觉塔">
        <a-select
          :value="model.freeze_vision_tower"
          @update:value="(v: boolean | null) => update('freeze_vision_tower', v)"
          allow-clear
          :options="[{ value: true, label: '是' }, { value: false, label: '否' }]"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="冻结多模态投影器">
        <a-select
          :value="model.freeze_multi_modal_projector"
          @update:value="(v: boolean | null) => update('freeze_multi_modal_projector', v)"
          allow-clear
          :options="[{ value: true, label: '是' }, { value: false, label: '否' }]"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="冻结语言模型">
        <a-select
          :value="model.freeze_language_model"
          @update:value="(v: boolean | null) => update('freeze_language_model', v)"
          allow-clear
          :options="[{ value: true, label: '是' }, { value: false, label: '否' }]"
        />
      </a-form-item>
    </a-col>
  </a-row>
</template>
