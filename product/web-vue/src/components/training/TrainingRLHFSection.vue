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
      <a-form-item label="偏好 Beta">
        <a-input-number :value="model.pref_beta" @update:value="(v: number | null) => update('pref_beta', v)" :min="0" :step="0.1" style="width: 100%;" />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="偏好 FTX">
        <a-input-number :value="model.pref_ftx" @update:value="(v: number | null) => update('pref_ftx', v)" :min="0" :step="0.1" style="width: 100%;" />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="偏好损失函数">
        <a-select
          :value="model.pref_loss"
          @update:value="(v: string | null) => update('pref_loss', v)"
          allow-clear
          :options="[
            { value: 'sigmoid', label: 'sigmoid' },
            { value: 'hinge', label: 'hinge' },
            { value: 'ipo', label: 'ipo' },
            { value: 'kto_pair', label: 'kto_pair' },
            { value: 'orpo', label: 'orpo' },
            { value: 'simpo', label: 'simpo' },
          ]"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="12">
      <a-form-item label="奖励模型">
        <a-select
          mode="tags"
          :value="model.reward_model"
          @update:value="(v: string[]) => update('reward_model', v)"
          placeholder="输入奖励模型 ID"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="PPO 分数归一">
        <a-switch :checked="model.ppo_score_norm" @update:checked="(v: boolean) => update('ppo_score_norm', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="PPO 白化奖励">
        <a-switch :checked="model.ppo_whiten_rewards" @update:checked="(v: boolean) => update('ppo_whiten_rewards', v)" />
      </a-form-item>
    </a-col>
  </a-row>
</template>
