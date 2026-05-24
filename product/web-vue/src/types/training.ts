export interface CommonModelConfig {
  model_name_or_path: string
  finetuning_type: string
  template: string
  checkpoint_path: string[]
  quantization_bit: number | null
  quantization_method: string
  rope_scaling: string | null
  booster: 'auto' | 'flashattn2' | 'unsloth' | 'liger_kernel'
}

export interface TrainingJobRequest extends CommonModelConfig {
  dataset: string
  name: string | null
  stage: string
  adapter_name_or_path: string[]

  learning_rate: number
  num_train_epochs: number
  per_device_train_batch_size: number
  gradient_accumulation_steps: number
  cutoff_len: number
  max_samples: number | null

  compute_type: 'bf16' | 'fp16' | 'fp32' | 'pure_bf16'
  lr_scheduler_type: string
  max_grad_norm: number
  logging_steps: number
  save_steps: number
  warmup_steps: number
  warmup_ratio: number | null
  val_size: number
  report_to: string

  packing: boolean
  neat_packing: boolean
  train_on_prompt: boolean
  mask_history: boolean
  resize_vocab: boolean
  use_llama_pro: boolean
  enable_thinking: boolean

  lora_rank: number
  lora_alpha: number
  lora_dropout: number
  loraplus_lr_ratio: number | null
  create_new_adapter: boolean
  use_rslora: boolean
  use_dora: boolean
  use_pissa: boolean
  pissa_convert: boolean
  lora_target: string
  additional_target: string | null
  neftune_alpha: number | null

  pref_beta: number | null
  pref_ftx: number | null
  pref_loss: string | null
  reward_model: string[]
  ppo_score_norm: boolean
  ppo_whiten_rewards: boolean

  freeze_trainable_layers: number | null
  freeze_trainable_modules: string | null
  freeze_extra_modules: string | null
  freeze_vision_tower: boolean | null
  freeze_multi_modal_projector: boolean | null
  freeze_language_model: boolean | null
  image_max_pixels: string | null
  image_min_pixels: string | null
  video_max_pixels: string | null
  video_min_pixels: string | null

  use_galore: boolean
  galore_rank: number | null
  galore_update_interval: number | null
  galore_scale: number | null
  galore_target: string | null
  use_apollo: boolean
  apollo_rank: number | null
  apollo_update_interval: number | null
  apollo_scale: number | null
  apollo_target: string | null
  use_badam: boolean
  badam_mode: string | null
  badam_switch_mode: string | null
  badam_switch_interval: number | null
  badam_update_ratio: number | null

  use_swanlab: boolean
  swanlab_project: string | null
  swanlab_run_name: string | null
  swanlab_workspace: string | null
  swanlab_api_key: string | null
  swanlab_mode: 'cloud' | 'local'

  ds_stage: 'none' | '2' | '3'
  ds_offload: boolean
  extra_args: Record<string, unknown>
}

export function defaultTrainingRequest(): TrainingJobRequest {
  return {
    model_name_or_path: '',
    finetuning_type: 'lora',
    template: 'qwen3_nothink',
    checkpoint_path: [],
    quantization_bit: null,
    quantization_method: 'bnb',
    rope_scaling: null,
    booster: 'auto',
    name: null,
    dataset: '',
    stage: 'sft',
    adapter_name_or_path: [],
    learning_rate: 1e-4,
    num_train_epochs: 1,
    per_device_train_batch_size: 1,
    gradient_accumulation_steps: 8,
    cutoff_len: 2048,
    max_samples: 100,
    compute_type: 'bf16',
    lr_scheduler_type: 'cosine',
    max_grad_norm: 1.0,
    logging_steps: 1,
    save_steps: 50,
    warmup_steps: 0,
    warmup_ratio: 0.1,
    val_size: 0,
    report_to: 'none',
    packing: false,
    neat_packing: false,
    train_on_prompt: false,
    mask_history: false,
    resize_vocab: false,
    use_llama_pro: false,
    enable_thinking: true,
    lora_rank: 8,
    lora_alpha: 16,
    lora_dropout: 0,
    loraplus_lr_ratio: null,
    create_new_adapter: false,
    use_rslora: false,
    use_dora: false,
    use_pissa: false,
    pissa_convert: false,
    lora_target: 'all',
    additional_target: null,
    neftune_alpha: null,
    pref_beta: null,
    pref_ftx: null,
    pref_loss: null,
    reward_model: [],
    ppo_score_norm: false,
    ppo_whiten_rewards: false,
    freeze_trainable_layers: null,
    freeze_trainable_modules: null,
    freeze_extra_modules: null,
    freeze_vision_tower: null,
    freeze_multi_modal_projector: null,
    freeze_language_model: null,
    image_max_pixels: null,
    image_min_pixels: null,
    video_max_pixels: null,
    video_min_pixels: null,
    use_galore: false,
    galore_rank: null,
    galore_update_interval: null,
    galore_scale: null,
    galore_target: null,
    use_apollo: false,
    apollo_rank: null,
    apollo_update_interval: null,
    apollo_scale: null,
    apollo_target: null,
    use_badam: false,
    badam_mode: null,
    badam_switch_mode: null,
    badam_switch_interval: null,
    badam_update_ratio: null,
    use_swanlab: false,
    swanlab_project: null,
    swanlab_run_name: null,
    swanlab_workspace: null,
    swanlab_api_key: null,
    swanlab_mode: 'cloud',
    ds_stage: 'none',
    ds_offload: false,
    extra_args: {},
  }
}
