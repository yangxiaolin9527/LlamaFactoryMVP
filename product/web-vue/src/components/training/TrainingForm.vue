<script setup lang="ts">
import { reactive, ref, computed } from 'vue'
import { message } from 'ant-design-vue'
import { useJobStore } from '@/stores/job'
import { previewTraining } from '@/api/training'
import { defaultTrainingRequest, type TrainingJobRequest } from '@/types/training'
import type { PreviewResponse } from '@/types/job'
import TrainingBasicSection from './TrainingBasicSection.vue'
import TrainingLoRASection from './TrainingLoRASection.vue'
import TrainingRLHFSection from './TrainingRLHFSection.vue'
import TrainingFreezeSection from './TrainingFreezeSection.vue'
import TrainingGaLoreSection from './TrainingGaLoreSection.vue'
import TrainingSwanLabSection from './TrainingSwanLabSection.vue'
import TrainingDeepSpeedSection from './TrainingDeepSpeedSection.vue'
import TrainingPreviewModal from './TrainingPreviewModal.vue'
import ConfigSaveModal from '@/components/common/ConfigSaveModal.vue'
import ConfigLoadModal from '@/components/common/ConfigLoadModal.vue'

const jobStore = useJobStore()

const formModel = reactive<TrainingJobRequest>(defaultTrainingRequest())
const activeKeys = ref<string[]>(['basic'])
const previewVisible = ref(false)
const previewLoading = ref(false)
const previewData = ref<PreviewResponse | null>(null)
const submitting = ref(false)

const saveConfigVisible = ref(false)
const loadConfigVisible = ref(false)

function onModelUpdate(v: TrainingJobRequest) {
  Object.assign(formModel, v)
}

const showLoRA = computed(() => formModel.finetuning_type === 'lora')
const showRLHF = computed(() => ['rm', 'ppo', 'dpo', 'kto'].includes(formModel.stage))
const showFreeze = computed(() => formModel.finetuning_type === 'freeze')

async function handlePreview() {
  previewVisible.value = true
  previewLoading.value = true
  previewData.value = null
  try {
    previewData.value = await previewTraining({ ...formModel })
  } catch (e: unknown) {
    message.error((e as Error).message || 'Preview failed')
    previewVisible.value = false
  } finally {
    previewLoading.value = false
  }
}

async function handleSubmit() {
  if (!formModel.dataset || !formModel.model_name_or_path || formModel.model_name_or_path === '__custom__') {
    message.warning('Please select a dataset and model.')
    return
  }
  submitting.value = true
  try {
    const status = await jobStore.createTrainingJob({ ...formModel })
    message.success(`Training job created: ${status.task_id}`)
  } catch (e: unknown) {
    message.error((e as Error).message || 'Failed to create job')
  } finally {
    submitting.value = false
  }
}

function handleConfigLoaded(payload: Record<string, unknown>) {
  Object.assign(formModel, payload)
  message.success('Config loaded into form')
}
</script>

<template>
  <a-form layout="vertical" size="small">
    <a-collapse v-model:activeKey="activeKeys">
      <!-- Basic Section (default expanded) -->
      <a-collapse-panel key="basic" header="Basic Configuration">
        <TrainingBasicSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- LoRA Section (conditional) -->
      <a-collapse-panel v-if="showLoRA" key="lora" header="LoRA Configuration">
        <TrainingLoRASection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- RLHF Section (conditional) -->
      <a-collapse-panel v-if="showRLHF" key="rlhf" header="RLHF Configuration">
        <TrainingRLHFSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- Freeze Section (conditional) -->
      <a-collapse-panel v-if="showFreeze" key="freeze" header="Freeze Tuning Configuration">
        <TrainingFreezeSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- Advanced Optimizers (collapsed) -->
      <a-collapse-panel key="optimizers" header="Advanced Optimizers (GaLore / APOLLO / BAdam)">
        <TrainingGaLoreSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- SwanLab (collapsed) -->
      <a-collapse-panel key="swanlab" header="SwanLab Tracking">
        <TrainingSwanLabSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- DeepSpeed (collapsed) -->
      <a-collapse-panel key="deepspeed" header="DeepSpeed">
        <TrainingDeepSpeedSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>
    </a-collapse>

    <div style="margin-top: 16px; display: flex; gap: 8px; flex-wrap: wrap;">
      <a-button type="primary" @click="handleSubmit" :loading="submitting">
        Create Job
      </a-button>
      <a-button @click="handlePreview">
        Preview
      </a-button>
      <a-button @click="saveConfigVisible = true">
        Save Config
      </a-button>
      <a-button @click="loadConfigVisible = true">
        Load Config
      </a-button>
    </div>
  </a-form>

  <TrainingPreviewModal
    v-model:visible="previewVisible"
    :preview="previewData"
    :loading="previewLoading"
  />

  <ConfigSaveModal
    v-model:visible="saveConfigVisible"
    kind="training"
    :payload="formModel as unknown as Record<string, unknown>"
  />

  <ConfigLoadModal
    v-model:visible="loadConfigVisible"
    kind="training"
    @loaded="handleConfigLoaded"
  />
</template>
