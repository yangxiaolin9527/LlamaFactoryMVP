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
    message.error((e as Error).message || '预览失败')
    previewVisible.value = false
  } finally {
    previewLoading.value = false
  }
}

async function handleSubmit() {
  if (!formModel.dataset || !formModel.model_name_or_path || formModel.model_name_or_path === '__custom__') {
    message.warning('请选择数据集和模型')
    return
  }
  submitting.value = true
  try {
    const status = await jobStore.createTrainingJob({ ...formModel })
    message.success(`训练任务已创建: ${status.task_id}`)
  } catch (e: unknown) {
    message.error((e as Error).message || '创建任务失败')
  } finally {
    submitting.value = false
  }
}

function handleConfigLoaded(payload: Record<string, unknown>) {
  Object.assign(formModel, payload)
  message.success('配置已加载到表单')
}
</script>

<template>
  <a-form layout="vertical" size="small">
    <a-collapse v-model:activeKey="activeKeys">
      <!-- Basic Section (default expanded) -->
      <a-collapse-panel key="basic" header="基础配置">
        <TrainingBasicSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- LoRA Section (conditional) -->
      <a-collapse-panel v-if="showLoRA" key="lora" header="LoRA 配置">
        <TrainingLoRASection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- RLHF Section (conditional) -->
      <a-collapse-panel v-if="showRLHF" key="rlhf" header="RLHF 配置">
        <TrainingRLHFSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- Freeze Section (conditional) -->
      <a-collapse-panel v-if="showFreeze" key="freeze" header="Freeze 微调配置">
        <TrainingFreezeSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- Advanced Optimizers (collapsed) -->
      <a-collapse-panel key="optimizers" header="高级优化器（GaLore / APOLLO / BAdam）">
        <TrainingGaLoreSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- SwanLab (collapsed) -->
      <a-collapse-panel key="swanlab" header="SwanLab 实验追踪">
        <TrainingSwanLabSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>

      <!-- DeepSpeed (collapsed) -->
      <a-collapse-panel key="deepspeed" header="DeepSpeed 分布式训练">
        <TrainingDeepSpeedSection :model="formModel" @update:model="onModelUpdate" />
      </a-collapse-panel>
    </a-collapse>

    <div style="margin-top: 16px; display: flex; gap: 8px; flex-wrap: wrap;">
      <a-button type="primary" @click="handleSubmit" :loading="submitting">
        创建任务
      </a-button>
      <a-button @click="handlePreview">
        预览
      </a-button>
      <a-button @click="saveConfigVisible = true">
        保存配置
      </a-button>
      <a-button @click="loadConfigVisible = true">
        加载配置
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
