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
  <a-card size="small" title="SwanLab">
    <template #extra>
      <a-switch :checked="model.use_swanlab" @update:checked="(v: boolean) => update('use_swanlab', v)" />
    </template>
    <template v-if="model.use_swanlab">
      <a-row :gutter="[16, 12]">
        <a-col :span="6">
          <a-form-item label="Project">
            <a-input :value="model.swanlab_project" @update:value="(v: string | null) => update('swanlab_project', v)" placeholder="llamafactory" />
          </a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Run Name">
            <a-input :value="model.swanlab_run_name" @update:value="(v: string | null) => update('swanlab_run_name', v)" placeholder="Optional" />
          </a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Workspace">
            <a-input :value="model.swanlab_workspace" @update:value="(v: string | null) => update('swanlab_workspace', v)" placeholder="Optional" />
          </a-form-item>
        </a-col>
        <a-col :span="6">
          <a-form-item label="Mode">
            <a-select
              :value="model.swanlab_mode"
              @update:value="(v: string) => update('swanlab_mode', v as 'cloud' | 'local')"
              :options="[{ value: 'cloud', label: 'Cloud' }, { value: 'local', label: 'Local' }]"
            />
          </a-form-item>
        </a-col>
      </a-row>
    </template>
  </a-card>
</template>
