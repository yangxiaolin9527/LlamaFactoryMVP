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

export interface EvaluationJobRequest extends CommonModelConfig {
  dataset: string
  predict: boolean
  cutoff_len: number
  max_samples: number | null
  per_device_eval_batch_size: number
  max_new_tokens: number
  top_p: number
  temperature: number
  extra_args: Record<string, unknown>
}

export function defaultEvaluationRequest(): EvaluationJobRequest {
  return {
    model_name_or_path: '',
    finetuning_type: 'lora',
    template: 'qwen3_nothink',
    checkpoint_path: [],
    quantization_bit: null,
    quantization_method: 'bnb',
    rope_scaling: null,
    booster: 'auto',
    dataset: '',
    predict: true,
    cutoff_len: 1024,
    max_samples: 100000,
    per_device_eval_batch_size: 2,
    max_new_tokens: 512,
    top_p: 0.7,
    temperature: 0.95,
    extra_args: {},
  }
}
