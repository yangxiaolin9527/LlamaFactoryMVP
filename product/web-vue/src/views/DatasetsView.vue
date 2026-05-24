<script setup lang="ts">
import { onMounted } from 'vue'
import { useDatasetStore } from '@/stores/dataset'
import DatasetList from '@/components/datasets/DatasetList.vue'
import DatasetUploadModal from '@/components/datasets/DatasetUploadModal.vue'
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { UploadOutlined } from '@ant-design/icons-vue'

const datasetStore = useDatasetStore()
const uploadVisible = ref(false)

onMounted(() => {
  datasetStore.fetchDatasets()
})

async function handleUploaded() {
  uploadVisible.value = false
  message.success('Dataset uploaded')
}
</script>

<template>
  <a-card
    title="Datasets"
    :bordered="false"
  >
    <template #extra>
      <a-button type="primary" @click="uploadVisible = true">
        <UploadOutlined /> Upload Dataset
      </a-button>
    </template>

    <DatasetList :datasets="datasetStore.datasets" :loading="datasetStore.loading" />
  </a-card>

  <DatasetUploadModal
    v-model:visible="uploadVisible"
    @uploaded="handleUploaded"
  />
</template>
