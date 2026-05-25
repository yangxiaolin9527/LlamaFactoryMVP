<script setup lang="ts">
import { reactive, ref } from 'vue'
import { message } from 'ant-design-vue'
import { useJobStore } from '@/stores/job'
import { previewExport } from '@/api/export'
import { defaultExportRequest, type ExportJobRequest } from '@/types/export'
import type { PreviewResponse } from '@/types/job'
import { useModelStore } from '@/stores/model'
import { useCapabilitiesStore } from '@/stores/capabilities'
import { onMounted } from 'vue'
import TrainingPreviewModal from '@/components/training/TrainingPreviewModal.vue'

const jobStore = useJobStore()
const modelStore = useModelStore()
const capabilitiesStore = useCapabilitiesStore()
const formModel = reactive<ExportJobRequest>(defaultExportRequest())
const previewVisible = ref(false)
const previewLoading = ref(false)
const previewData = ref<PreviewResponse | null>(null)
const submitting = ref(false)

onMounted(() => { modelStore.fetchModels() })

function update<K extends keyof ExportJobRequest>(key: K, value: ExportJobRequest[K]) { ;(formModel as Record<string, unknown>)[key] = value }

async function handlePreview() {
  previewVisible.value = true; previewLoading.value = true; previewData.value = null
  try { previewData.value = await previewExport({ ...formModel }) }
  catch (e: unknown) { message.error((e as Error).message || '预览失败'); previewVisible.value = false }
  finally { previewLoading.value = false }
}

async function handleSubmit() {
  if (!formModel.model_name_or_path || !formModel.export_dir) { message.warning('请提供模型和导出路径'); return }
  submitting.value = true
  try { const s = await jobStore.createExportJob({ ...formModel }); message.success(`导出任务已创建: ${s.task_id}`) }
  catch (e: unknown) { message.error((e as Error).message || '创建任务失败') }
  finally { submitting.value = false }
}
</script>

<template>
  <a-form layout="vertical" size="small">
    <a-row :gutter="[16, 16]">
      <a-col :span="12">
        <a-form-item label="模型">
          <a-select :value="formModel.model_name_or_path" @update:value="(v: string) => update('model_name_or_path', v)" :options="[...modelStore.models.map(m => ({ value: m.id, label: `${m.name || m.id} (${m.source})` })), { value: '__custom__', label: '自定义...' }]" :loading="modelStore.loading" placeholder="选择模型" show-search />
        </a-form-item>
      </a-col>
      <a-col :span="12" v-if="formModel.model_name_or_path === '__custom__'">
        <a-form-item label="自定义模型路径" required><a-input @update:value="(v: string) => update('model_name_or_path', v)" placeholder="路径或 HF 模型 ID" /></a-form-item>
      </a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="8"><a-form-item label="微调方式"><a-select :value="formModel.finetuning_type" @update:value="(v: string) => update('finetuning_type', v)" :options="capabilitiesStore.finetuningTypeOptions" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="对话模板"><a-select :value="formModel.template" @update:value="(v: string) => update('template', v)" :options="capabilitiesStore.templates.map(t => ({ value: t, label: t }))" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="适配器路径"><a-select mode="tags" :value="formModel.adapter_name_or_path" @update:value="(v: string[]) => update('adapter_name_or_path', v)" placeholder="可选，添加适配器路径" /></a-form-item></a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="12"><a-form-item label="导出目录" required><a-input :value="formModel.export_dir" @update:value="(v: string) => update('export_dir', v)" placeholder="/path/to/export/dir" /></a-form-item></a-col>
      <a-col :span="6"><a-form-item label="分片大小 (GB)"><a-input-number :value="formModel.export_size" @update:value="(v: number) => update('export_size', v)" :min="1" style="width: 100%;" /></a-form-item></a-col>
      <a-col :span="6"><a-form-item label="设备"><a-radio-group :value="formModel.export_device" @update:value="(v: string) => update('export_device', v as 'cpu' | 'auto')"><a-radio value="cpu">CPU</a-radio><a-radio value="auto">Auto</a-radio></a-radio-group></a-form-item></a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="8"><a-form-item label="量化位数"><a-select :value="formModel.export_quantization_bit" @update:value="(v: number | null) => update('export_quantization_bit', v)" :options="capabilitiesStore.exportQuantizationBits.map(b => ({ value: b === 'none' ? null : Number(b), label: b === 'none' ? '不量化' : `${b}-bit` }))" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="量化数据集"><a-input :value="formModel.export_quantization_dataset" @update:value="(v: string | null) => update('export_quantization_dataset', v)" placeholder="可选" /></a-form-item></a-col>
      <a-col :span="8"><a-form-item label="Hub 模型 ID"><a-input :value="formModel.export_hub_model_id" @update:value="(v: string | null) => update('export_hub_model_id', v)" placeholder="user/model-name（可选）" /></a-form-item></a-col>
    </a-row>
    <a-row :gutter="[16, 16]">
      <a-col :span="8"><a-form-item label="Legacy 格式"><a-switch :checked="formModel.export_legacy_format" @update:checked="(v: boolean) => update('export_legacy_format', v)" /></a-form-item></a-col>
    </a-row>
    <div style="margin-top: 16px; display: flex; gap: 8px;">
      <a-button type="primary" @click="handleSubmit" :loading="submitting">创建任务</a-button>
      <a-button @click="handlePreview">预览</a-button>
    </div>
  </a-form>
  <TrainingPreviewModal v-model:visible="previewVisible" :preview="previewData" :loading="previewLoading" />
</template>
