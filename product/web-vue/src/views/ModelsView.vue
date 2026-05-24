<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { message } from 'ant-design-vue'
import { useModelStore } from '@/stores/model'
import ModelList from '@/components/models/ModelList.vue'
import ModelRegisterModal from '@/components/models/ModelRegisterModal.vue'
import ModelUploadModal from '@/components/models/ModelUploadModal.vue'
import { PlusOutlined, UploadOutlined } from '@ant-design/icons-vue'

const modelStore = useModelStore()
const registerVisible = ref(false)
const uploadVisible = ref(false)

onMounted(() => {
  modelStore.fetchModels()
})

function onRegistered() {
  registerVisible.value = false
  message.success('Model registered')
}

function onUploaded() {
  uploadVisible.value = false
  message.success('Model uploaded')
}
</script>

<template>
  <a-card
    title="Models"
    :bordered="false"
  >
    <template #extra>
      <a-space>
        <a-button @click="registerVisible = true">
          <PlusOutlined /> Register Local
        </a-button>
        <a-button type="primary" @click="uploadVisible = true">
          <UploadOutlined /> Upload ZIP
        </a-button>
      </a-space>
    </template>

    <ModelList :models="modelStore.models" :loading="modelStore.loading" />
  </a-card>

  <ModelRegisterModal v-model:visible="registerVisible" @registered="onRegistered" />
  <ModelUploadModal v-model:visible="uploadVisible" @uploaded="onUploaded" />
</template>
