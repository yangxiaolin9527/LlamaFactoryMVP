export interface CapabilityResponse {
  training_stages: string[]
  finetuning_types: string[]
  templates: string[]
  quantization_bits: string[]
  quantization_methods: string[]
  boosters: string[]
  infer_backends: string[]
  export_quantization_bits: string[]
}
