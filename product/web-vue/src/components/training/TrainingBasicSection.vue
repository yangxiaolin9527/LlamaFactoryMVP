<script setup lang="ts">
import type { TrainingJobRequest } from '@/types/training'
import { useModelStore } from '@/stores/model'
import { useDatasetStore } from '@/stores/dataset'
import { useCapabilitiesStore } from '@/stores/capabilities'
import { onMounted } from 'vue'

const props = defineProps<{
  model: TrainingJobRequest
}>()

const emit = defineEmits<{
  'update:model': [value: TrainingJobRequest]
}>()

const modelStore = useModelStore()
const datasetStore = useDatasetStore()
const capabilitiesStore = useCapabilitiesStore()

onMounted(() => {
  modelStore.fetchModels()
  datasetStore.fetchDatasets()
})

function update<K extends keyof TrainingJobRequest>(key: K, value: TrainingJobRequest[K]) {
  emit('update:model', { ...props.model, [key]: value })
}
</script>

<template>
  <a-row :gutter="[16, 16]">
    <a-col :span="12">
      <a-form-item label="Task Name">
        <a-input
          :value="model.name"
          @update:value="(v: string) => update('name', v || null)"
          placeholder="Optional name for this training job"
          allow-clear
        />
      </a-form-item>
    </a-col>
    <a-col :span="12" />
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="12">
      <a-form-item label="Dataset" required>
        <a-select
          :value="model.dataset"
          @update:value="(v: string) => update('dataset', v)"
          :options="datasetStore.datasets.map(d => ({ value: d.id, label: `${d.id} (${d.source}, ${d.formatting})` }))"
          :loading="datasetStore.loading"
          placeholder="Select dataset"
          show-search
        />
      </a-form-item>
    </a-col>
    <a-col :span="12">
      <a-form-item label="Model">
        <a-select
          :value="model.model_name_or_path"
          @update:value="(v: string) => update('model_name_or_path', v)"
          :options="[
            ...modelStore.models.map(m => ({ value: m.id, label: `${m.name || m.id} (${m.source})` })),
            { value: '__custom__', label: 'Custom...' },
          ]"
          :loading="modelStore.loading"
          placeholder="Select model"
          show-search
        />
      </a-form-item>
    </a-col>
    <a-col :span="24" v-if="model.model_name_or_path === '__custom__'">
      <a-form-item label="Custom Model ID or Path" required>
        <a-input
          placeholder="Qwen/Qwen3-4B-Instruct-2507 or /path/to/model"
          @update:value="(v: string) => { model.model_name_or_path = v; update('model_name_or_path', v) }"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="8">
      <a-form-item label="Stage">
        <a-select
          :value="model.stage"
          @update:value="(v: string) => update('stage', v)"
          :options="capabilitiesStore.stageOptions"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Finetuning Type">
        <a-select
          :value="model.finetuning_type"
          @update:value="(v: string) => update('finetuning_type', v)"
          :options="capabilitiesStore.finetuningTypeOptions"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Template">
        <a-select
          :value="model.template"
          @update:value="(v: string) => update('template', v)"
          :options="capabilitiesStore.templates.map(t => ({ value: t, label: t }))"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="6">
      <a-form-item label="Learning Rate">
        <a-input-number
          :value="model.learning_rate"
          @update:value="(v: number) => update('learning_rate', v)"
          :min="0" :step="0.0001" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Epochs">
        <a-input-number
          :value="model.num_train_epochs"
          @update:value="(v: number) => update('num_train_epochs', v)"
          :min="0.1" :step="0.5" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Batch Size">
        <a-input-number
          :value="model.per_device_train_batch_size"
          @update:value="(v: number) => update('per_device_train_batch_size', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Grad Accum">
        <a-input-number
          :value="model.gradient_accumulation_steps"
          @update:value="(v: number) => update('gradient_accumulation_steps', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="6">
      <a-form-item label="Cutoff Len">
        <a-input-number
          :value="model.cutoff_len"
          @update:value="(v: number) => update('cutoff_len', v)"
          :min="4" :step="128" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Max Samples">
        <a-input-number
          :value="model.max_samples"
          @update:value="(v: number | null) => update('max_samples', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Val Size">
        <a-input-number
          :value="model.val_size"
          @update:value="(v: number) => update('val_size', v)"
          :min="0" :max="1" :step="0.05" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Compute Type">
        <a-select
          :value="model.compute_type"
          @update:value="(v: string) => update('compute_type', v as TrainingJobRequest['compute_type'])"
          :options="[
            { value: 'bf16', label: 'bf16' },
            { value: 'fp16', label: 'fp16' },
            { value: 'fp32', label: 'fp32' },
            { value: 'pure_bf16', label: 'pure_bf16' },
          ]"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="6">
      <a-form-item label="Save Steps">
        <a-input-number
          :value="model.save_steps"
          @update:value="(v: number) => update('save_steps', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Logging Steps">
        <a-input-number
          :value="model.logging_steps"
          @update:value="(v: number) => update('logging_steps', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Warmup Steps">
        <a-input-number
          :value="model.warmup_steps"
          @update:value="(v: number) => update('warmup_steps', v)"
          :min="0" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Warmup Ratio">
        <a-input-number
          :value="model.warmup_ratio"
          @update:value="(v: number | null) => update('warmup_ratio', v)"
          :min="0" :max="1" :step="0.05" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="8">
      <a-form-item label="LR Scheduler">
        <a-select
          :value="model.lr_scheduler_type"
          @update:value="(v: string) => update('lr_scheduler_type', v)"
          :options="[
            { value: 'linear', label: 'linear' },
            { value: 'cosine', label: 'cosine' },
            { value: 'cosine_with_restarts', label: 'cosine_with_restarts' },
            { value: 'polynomial', label: 'polynomial' },
            { value: 'constant', label: 'constant' },
          ]"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Quantization">
        <a-select
          :value="model.quantization_bit"
          @update:value="(v: number | null) => update('quantization_bit', v)"
          :options="capabilitiesStore.quantizationBits.map(b => ({ value: b === 'none' ? null : Number(b), label: b === 'none' ? 'None' : `${b}-bit` }))"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Quant Method">
        <a-select
          :value="model.quantization_method"
          @update:value="(v: string) => update('quantization_method', v)"
          :options="capabilitiesStore.quantizationMethods.map(m => ({ value: m, label: m }))"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="8">
      <a-form-item label="Booster">
        <a-select
          :value="model.booster"
          @update:value="(v: string) => update('booster', v as TrainingJobRequest['booster'])"
          :options="capabilitiesStore.boosters.map(b => ({ value: b, label: b }))"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Max Grad Norm">
        <a-input-number
          :value="model.max_grad_norm"
          @update:value="(v: number) => update('max_grad_norm', v)"
          :min="0" :step="0.1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="Report To">
        <a-select
          :value="model.report_to"
          @update:value="(v: string) => update('report_to', v)"
          :options="[
            { value: 'none', label: 'none' },
            { value: 'wandb', label: 'wandb' },
            { value: 'tensorboard', label: 'tensorboard' },
            { value: 'swanlab', label: 'swanlab' },
          ]"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="6">
      <a-form-item label="Packing">
        <a-switch :checked="model.packing" @update:checked="(v: boolean) => update('packing', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Neat Packing">
        <a-switch :checked="model.neat_packing" @update:checked="(v: boolean) => update('neat_packing', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Train on Prompt">
        <a-switch :checked="model.train_on_prompt" @update:checked="(v: boolean) => update('train_on_prompt', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Resize Vocab">
        <a-switch :checked="model.resize_vocab" @update:checked="(v: boolean) => update('resize_vocab', v)" />
      </a-form-item>
    </a-col>
  </a-row>
</template>
