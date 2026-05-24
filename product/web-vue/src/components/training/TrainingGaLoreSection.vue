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
  <!-- GaLore -->
  <a-card size="small" title="GaLore" style="margin-bottom: 12px;">
    <template #extra>
      <a-switch :checked="model.use_galore" @update:checked="(v: boolean) => update('use_galore', v)" />
    </template>
    <template v-if="model.use_galore">
      <a-row :gutter="[16, 12]">
        <a-col :span="6">
          <a-form-item label="Rank"><a-input-number :value="model.galore_rank" @update:value="(v: number | null) => update('galore_rank', v)" :min="1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Update Interval"><a-input-number :value="model.galore_update_interval" @update:value="(v: number | null) => update('galore_update_interval', v)" :min="1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Scale"><a-input-number :value="model.galore_scale" @update:value="(v: number | null) => update('galore_scale', v)" :min="0" :step="0.1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Target"><a-input :value="model.galore_target" @update:value="(v: string | null) => update('galore_target', v)" placeholder="Optional" /></a-form-item>
        </a-col>
      </a-row>
    </template>
  </a-card>

  <!-- APOLLO -->
  <a-card size="small" title="APOLLO" style="margin-bottom: 12px;">
    <template #extra>
      <a-switch :checked="model.use_apollo" @update:checked="(v: boolean) => update('use_apollo', v)" />
    </template>
    <template v-if="model.use_apollo">
      <a-row :gutter="[16, 12]">
        <a-col :span="6">
          <a-form-item label="Rank"><a-input-number :value="model.apollo_rank" @update:value="(v: number | null) => update('apollo_rank', v)" :min="1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Update Interval"><a-input-number :value="model.apollo_update_interval" @update:value="(v: number | null) => update('apollo_update_interval', v)" :min="1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Scale"><a-input-number :value="model.apollo_scale" @update:value="(v: number | null) => update('apollo_scale', v)" :min="0" :step="0.1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Target"><a-input :value="model.apollo_target" @update:value="(v: string | null) => update('apollo_target', v)" placeholder="Optional" /></a-form-item>
        </a-col>
      </a-row>
    </template>
  </a-card>

  <!-- BAdam -->
  <a-card size="small" title="BAdam">
    <template #extra>
      <a-switch :checked="model.use_badam" @update:checked="(v: boolean) => update('use_badam', v)" />
    </template>
    <template v-if="model.use_badam">
      <a-row :gutter="[16, 12]">
        <a-col :span="6">
          <a-form-item label="Mode"><a-select :value="model.badam_mode" @update:value="(v: string | null) => update('badam_mode', v)" :options="[{ value: 'layer', label: 'layer' }, { value: 'ratio', label: 'ratio' }]" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Switch Mode"><a-select :value="model.badam_switch_mode" @update:value="(v: string | null) => update('badam_switch_mode', v)" :options="[{ value: 'ascending', label: 'ascending' }, { value: 'descending', label: 'descending' }, { value: 'random', label: 'random' }]" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Switch Interval"><a-input-number :value="model.badam_switch_interval" @update:value="(v: number | null) => update('badam_switch_interval', v)" :min="1" style="width: 100%;" /></a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Update Ratio"><a-input-number :value="model.badam_update_ratio" @update:value="(v: number | null) => update('badam_update_ratio', v)" :min="0" :max="1" :step="0.05" style="width: 100%;" /></a-form-item>
        </a-col>
      </a-row>
    </template>
  </a-card>
</template>
