export interface CommonModelConfig {
  model_name_or_path: string
  finetuning_type: string
  template: string
  checkpoint_path: string[]
  quantization_bit: number | null
  quantization_method: string
  rope_scaling: string | null
  booster: string
}

export interface ExportJobRequest extends CommonModelConfig {
  adapter_name_or_path: string[]
  export_dir: string
  export_size: number
  export_quantization_bit: number | null
  export_quantization_dataset: string | null
  export_device: 'cpu' | 'auto'
  export_legacy_format: boolean
  export_hub_model_id: string | null
  extra_args: Record<string, unknown>
}

export function defaultExportRequest(): ExportJobRequest {
  return {
    model_name_or_path: '',
    finetuning_type: 'lora',
    template: 'qwen3_nothink',
    checkpoint_path: [],
    quantization_bit: null,
    quantization_method: 'bnb',
    rope_scaling: null,
    booster: 'auto',
    adapter_name_or_path: [],
    export_dir: '',
    export_size: 5,
    export_quantization_bit: null,
    export_quantization_dataset: null,
    export_device: 'cpu',
    export_legacy_format: false,
    export_hub_model_id: null,
    extra_args: {},
  }
}
