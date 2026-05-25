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
      <a-form-item label="任务名称">
        <a-input
          :value="model.name"
          @update:value="(v: string) => update('name', v || null)"
          placeholder="可选，为本次训练起一个名字"
          allow-clear
        />
      </a-form-item>
    </a-col>
    <a-col :span="12" />
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="12">
      <a-form-item label="数据集" required>
        <a-select
          :value="model.dataset"
          @update:value="(v: string) => update('dataset', v)"
          :options="datasetStore.datasets.map(d => ({ value: d.id, label: `${d.id} (${d.source}, ${d.formatting})` }))"
          :loading="datasetStore.loading"
          placeholder="选择数据集"
          show-search
        />
      </a-form-item>
    </a-col>
    <a-col :span="12">
      <a-form-item label="模型">
        <a-select
          :value="model.model_name_or_path"
          @update:value="(v: string) => update('model_name_or_path', v)"
          :options="[
            ...modelStore.models.map(m => ({ value: m.id, label: `${m.name || m.id} (${m.source})` })),
            { value: '__custom__', label: '自定义...' },
          ]"
          :loading="modelStore.loading"
          placeholder="选择模型"
          show-search
        />
      </a-form-item>
    </a-col>
    <a-col :span="24" v-if="model.model_name_or_path === '__custom__'">
      <a-form-item label="自定义模型 ID 或路径" required>
        <a-input
          placeholder="Qwen/Qwen3-4B-Instruct-2507 或 /path/to/model"
          @update:value="(v: string) => { model.model_name_or_path = v; update('model_name_or_path', v) }"
        />
      </a-form-item>
    </a-col>
  </a-row>

  <a-row :gutter="[16, 16]">
    <a-col :span="8">
      <a-form-item label="训练阶段">
        <a-select
          :value="model.stage"
          @update:value="(v: string) => update('stage', v)"
          :options="capabilitiesStore.stageOptions"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="微调方式">
        <a-select
          :value="model.finetuning_type"
          @update:value="(v: string) => update('finetuning_type', v)"
          :options="capabilitiesStore.finetuningTypeOptions"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="对话模板">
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
      <a-form-item label="学习率">
        <a-input-number
          :value="model.learning_rate"
          @update:value="(v: number) => update('learning_rate', v)"
          :min="0" :step="0.0001" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="训练轮数">
        <a-input-number
          :value="model.num_train_epochs"
          @update:value="(v: number) => update('num_train_epochs', v)"
          :min="0.1" :step="0.5" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="批次大小">
        <a-input-number
          :value="model.per_device_train_batch_size"
          @update:value="(v: number) => update('per_device_train_batch_size', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="梯度累积">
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
      <a-form-item label="截断长度">
        <a-input-number
          :value="model.cutoff_len"
          @update:value="(v: number) => update('cutoff_len', v)"
          :min="4" :step="128" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="最大样本数">
        <a-input-number
          :value="model.max_samples"
          @update:value="(v: number | null) => update('max_samples', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="验证集比例">
        <a-input-number
          :value="model.val_size"
          @update:value="(v: number) => update('val_size', v)"
          :min="0" :max="1" :step="0.05" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="计算精度">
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
      <a-form-item label="保存步数">
        <a-input-number
          :value="model.save_steps"
          @update:value="(v: number) => update('save_steps', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="日志步数">
        <a-input-number
          :value="model.logging_steps"
          @update:value="(v: number) => update('logging_steps', v)"
          :min="1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="预热步数">
        <a-input-number
          :value="model.warmup_steps"
          @update:value="(v: number) => update('warmup_steps', v)"
          :min="0" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="预热比例">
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
      <a-form-item label="学习率调度器">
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
      <a-form-item label="量化位数">
        <a-select
          :value="model.quantization_bit"
          @update:value="(v: number | null) => update('quantization_bit', v)"
          :options="capabilitiesStore.quantizationBits.map(b => ({ value: b === 'none' ? null : Number(b), label: b === 'none' ? '不量化' : `${b}-bit` }))"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="量化方法">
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
      <a-form-item label="加速器">
        <a-select
          :value="model.booster"
          @update:value="(v: string) => update('booster', v as TrainingJobRequest['booster'])"
          :options="capabilitiesStore.boosters.map(b => ({ value: b, label: b }))"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="最大梯度范数">
        <a-input-number
          :value="model.max_grad_norm"
          @update:value="(v: number) => update('max_grad_norm', v)"
          :min="0" :step="0.1" style="width: 100%;"
        />
      </a-form-item>
    </a-col>
    <a-col :span="8">
      <a-form-item label="实验报告">
        <a-select
          :value="model.report_to"
          @update:value="(v: string) => update('report_to', v)"
          :options="[
            { value: 'none', label: '不报告' },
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
      <a-form-item label="打包序列">
        <a-switch :checked="model.packing" @update:checked="(v: boolean) => update('packing', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="紧凑打包">
        <a-switch :checked="model.neat_packing" @update:checked="(v: boolean) => update('neat_packing', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="Prompt 参与训练">
        <a-switch :checked="model.train_on_prompt" @update:checked="(v: boolean) => update('train_on_prompt', v)" />
      </a-form-item>
    </a-col>
    <a-col :span="6">
      <a-form-item label="扩充词表">
        <a-switch :checked="model.resize_vocab" @update:checked="(v: boolean) => update('resize_vocab', v)" />
      </a-form-item>
    </a-col>
  </a-row>
</template>
