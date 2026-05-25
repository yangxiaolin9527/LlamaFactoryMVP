<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useDatasetStore } from '@/stores/dataset'
import { message } from 'ant-design-vue'
import { UploadOutlined, PlusOutlined } from '@ant-design/icons-vue'
import DatasetList from '@/components/datasets/DatasetList.vue'
import DatasetUploadModal from '@/components/datasets/DatasetUploadModal.vue'
import DatasetRegisterModal from '@/components/datasets/DatasetRegisterModal.vue'

const datasetStore = useDatasetStore()
const uploadVisible = ref(false)
const registerVisible = ref(false)

onMounted(() => {
  datasetStore.fetchDatasets()
})

function handleUploaded() {
  uploadVisible.value = false
  message.success('数据集已上传')
}

function handleRegistered() {
  registerVisible.value = false
  message.success('数据集已注册')
}
</script>

<template>
  <a-card title="数据集" :bordered="false">
    <template #extra>
      <a-space>
        <a-button @click="registerVisible = true">
          <PlusOutlined /> 注册本地
        </a-button>
        <a-button type="primary" @click="uploadVisible = true">
          <UploadOutlined /> 上传
        </a-button>
      </a-space>
    </template>
    <DatasetList :datasets="datasetStore.datasets" :loading="datasetStore.loading" />
  </a-card>

  <DatasetUploadModal v-model:visible="uploadVisible" @uploaded="handleUploaded" />
  <DatasetRegisterModal v-model:visible="registerVisible" @registered="handleRegistered" />
</template>
