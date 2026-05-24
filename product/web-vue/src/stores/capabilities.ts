import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getCapabilities } from '@/api/capabilities'

export const useCapabilitiesStore = defineStore('capabilities', () => {
  const trainingStages = ref<string[]>([])
  const finetuningTypes = ref<string[]>([])
  const templates = ref<string[]>([])
  const quantizationBits = ref<string[]>([])
  const quantizationMethods = ref<string[]>([])
  const boosters = ref<string[]>([])
  const inferBackends = ref<string[]>([])
  const exportQuantizationBits = ref<string[]>([])
  const loading = ref(false)
  const loaded = ref(false)

  const stageOptions = computed(() => trainingStages.value.map(s => ({ value: s, label: s.toUpperCase() })))
  const finetuningTypeOptions = computed(() => finetuningTypes.value.map(s => ({ value: s, label: s.toUpperCase() })))

  async function fetchCapabilities() {
    if (loaded.value) return
    loading.value = true
    try {
      const data = await getCapabilities()
      trainingStages.value = data.training_stages
      finetuningTypes.value = data.finetuning_types
      templates.value = data.templates
      quantizationBits.value = data.quantization_bits
      quantizationMethods.value = data.quantization_methods
      boosters.value = data.boosters
      inferBackends.value = data.infer_backends
      exportQuantizationBits.value = data.export_quantization_bits
      loaded.value = true
    } finally {
      loading.value = false
    }
  }

  return {
    trainingStages, finetuningTypes, templates, quantizationBits, quantizationMethods,
    boosters, inferBackends, exportQuantizationBits, loading, loaded,
    stageOptions, finetuningTypeOptions,
    fetchCapabilities,
  }
})
