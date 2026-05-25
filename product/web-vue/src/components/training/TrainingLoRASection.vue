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
    <a-col :span="6">
      <a-form-item label="LoRA 秩">
        <a-input-number :value="model.lora_rank" @update:value="(v: number) => update('lora_rank', v)" :min="1" style="width: 100%;" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="LoRA Alpha">
        <a-input-number :value="model.lora_alpha" @update:value="(v: number) => update('lora_alpha', v)" :min="1" style="width: 100%;" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="LoRA Dropout">
        <a-input-number :value="model.lora_dropout" @update:value="(v: number) => update('lora_dropout', v)" :min="0" :max="1" :step="0.01" style="width: 100%;" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="LoRA+ LR 比率">
        <a-input-number :value="model.loraplus_lr_ratio" @update:value="(v: number | null) => update('loraplus_lr_ratio', v)" :min="0" style="width: 100%;" />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="12">
      <a-form-item label="LoRA 目标模块">
        <a-input :value="model.lora_target" @update:value="(v: string) => update('lora_target', v)" placeholder="all" />
      </a-form-item>
    </a-col>
    <a-col :span="12">
      <a-form-item label="附加目标">
        <a-input :value="model.additional_target" @update:value="(v: string | null) => update('additional_target', v)" placeholder="可选" />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="4">
      <a-form-item label="rsLoRA">
        <a-switch :checked="model.use_rslora" @update:checked="(v: boolean) => update('use_rslora', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="4">
      <a-form-item label="DoRA">
        <a-switch :checked="model.use_dora" @update:checked="(v: boolean) => update('use_dora', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="4">
      <a-form-item label="PiSSA">
        <a-switch :checked="model.use_pissa" @update:checked="(v: boolean) => update('use_pissa', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="4">
      <a-form-item label="新建适配器">
        <a-switch :checked="model.create_new_adapter" @update:checked="(v: boolean) => update('create_new_adapter', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="NEFTune Alpha">
        <a-input-number :value="model.neftune_alpha" @update:value="(v: number | null) => update('neftune_alpha', v)" :min="0" style="width: 100%;" />
      </a-form-item>
    </a-col>
  </a-row>
</template>
