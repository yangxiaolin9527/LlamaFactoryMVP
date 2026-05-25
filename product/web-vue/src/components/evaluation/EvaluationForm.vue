<script setup lang="ts">
import { reactive, ref } from 'vue'
import { message } from 'ant-design-vue'
import { useJobStore } from '@/stores/job'
import { previewEvaluation } from '@/api/evaluation'
import { defaultEvaluationRequest, type EvaluationJobRequest } from '@/types/evaluation'
import type { PreviewResponse } from '@/types/job'
import { useModelStore } from '@/stores/model'
import { useDatasetStore } from '@/stores/dataset'
import { useCapabilitiesStore } from '@/stores/capabilities'
import { onMounted } from 'vue'
import TrainingPreviewModal from '@/components/training/TrainingPreviewModal.vue'

const jobStore = useJobStore()
const modelStore = useModelStore()
const datasetStore = useDatasetStore()
const capabilitiesStore = useCapabilitiesStore()

const formModel = reactive<EvaluationJobRequest>(defaultEvaluationRequest())
const previewVisible = ref(false)
const previewLoading = ref(false)
const previewData = ref<PreviewResponse | null>(null)
const submitting = ref(false)

onMounted(() => { modelStore.fetchModels(); datasetStore.fetchDatasets() })

function update<K extends keyof EvaluationJobRequest>(key: K, value: EvaluationJobRequest[K]) {
  ;(formModel as Record<string, unknown>)[key] = value
}

async function handlePreview() {
  previewVisible.value = true; previewLoading.value = true; previewData.value = null
  try { previewData.value = await previewEvaluation({ ...formModel }) }
  catch (e: unknown) { message.error((e as Error).message || '预览失败'); previewVisible.value = false }
  finally { previewLoading.value = false }
}

async function handleSubmit() {
  if (!formModel.dataset || !formModel.model_name_or_path) { message.warning('请选择数据集和模型'); return }
  submitting.value = true
  try { const s = await jobStore.createEvaluationJob({ ...formModel }); message.success(`评估任务已创建: ${s.task_id}`) }
  catch (e: unknown) { message.error((e as Error).message || '创建任务失败') }
  finally { submitting.value = false }
}
</script>

<template>
  <a-form layout="vertical" size="small">
    <a-row :gutter="[16, 16]">
      <a-col :span="12">
        <a-form-item label="数据集" required>
          <a-select :value="formModel.dataset" @update:value="(v: string) => update('dataset', v)" :options="datasetStore.datasets.map(d => ({ value: d.id, label: `${d.id} (${d.source})` }))" :loading="datasetStore.loading" placeholder="选择数据集" show-search />
        </a-form-item>
      </a-col>
      <a-col :span="12">
        <a-form-item label="模型">
          <a-select :value="formModel.model_name_or_path" @update:value="(v: string) => update('model_name_or_path', v)" :options="[...modelStore.models.map(m => ({ value: m.id, label: `${m.name || m.id} (${m.source})` })), { value: '__custom__', label: '自定义...' }]" :loading="modelStore.loading" placeholder="选择模型" show-search />
        </a-form-item>
      </a-col>
      <a-col :span="24" v-if="formModel.model_name_or_path === '__custom__'">
        <a-form-item label="自定义模型 ID 或路径" required>
          <a-input @update:value="(v: string) => update('model_name_or_path', v)" placeholder="Qwen/Qwen3-4B-Instruct-2507" />
        </a-form-item>
      </a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="8"><a-form-item label="微调方式"><a-select :value="formModel.finetuning_type" @update:value="(v: string) => update('finetuning_type', v)" :options="capabilitiesStore.finetuningTypeOptions" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="对话模板"><a-select :value="formModel.template" @update:value="(v: string) => update('template', v)" :options="capabilitiesStore.templates.map(t => ({ value: t, label: t }))" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="预测模式"><a-switch :checked="formModel.predict" @update:checked="(v: boolean) => update('predict', v)" /></a-form-item></a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="6"><a-form-item label="截断长度"><a-input-number :value="formModel.cutoff_len" @update:value="(v: number) => update('cutoff_len', v)" :min="4" :step="128" style="width: 100%;" /></a-form-item></a-col>
      <a-col :span="6"><a-form-item label="最大样本数"><a-input-number :value="formModel.max_samples" @update:value="(v: number | null) => update('max_samples', v)" :min="1" style="width: 100%;" /></a-form-item></a-col>
      <a-col :span="6"><a-form-item label="批次大小"><a-input-number :value="formModel.per_device_eval_batch_size" @update:value="(v: number) => update('per_device_eval_batch_size', v)" :min="1" style="width: 100%;" /></a-form-item></a-col>
      <a-col :span="6"><a-form-item label="最大生成长度"><a-input-number :value="formModel.max_new_tokens" @update:value="(v: number) => update('max_new_tokens', v)" :min="1" style="width: 100%;" /></a-form-item></a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="8"><a-form-item label="Temperature"><a-input-number :value="formModel.temperature" @update:value="(v: number) => update('temperature', v)" :min="0" :step="0.05" style="width: 100%;" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="Top P"><a-input-number :value="formModel.top_p" @update:value="(v: number) => update('top_p', v)" :min="0" :max="1" :step="0.05" style="width: 100%;" /></a-form-item></a-col>
    </a-row>
    <div style="margin-top: 16px; display: flex; gap: 8px;">
      <a-button type="primary" @click="handleSubmit" :loading="submitting">创建任务</a-button>
      <a-button @click="handlePreview">预览</a-button>
    </div>
  </a-form>
  <TrainingPreviewModal v-model:visible="previewVisible" :preview="previewData" :loading="previewLoading" />
</template>
