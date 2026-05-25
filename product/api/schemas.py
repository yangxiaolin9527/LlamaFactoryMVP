from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ApiError(BaseModel):
    code: str
    message: str


class ApiResponse(BaseModel):
    success: bool
    data: Any | None = None
    error: ApiError | None = None


class DatasetInfo(BaseModel):
    id: str
    name: str
    source: Literal["builtin", "uploaded"]
    formatting: Literal["alpaca", "sharegpt"] = "alpaca"
    file_name: str | None = None
    example_count: int | None = None


class ModelInfo(BaseModel):
    id: str
    name: str | None = None
    source: Literal["recommended", "local", "uploaded"] = "recommended"
    template: str = "qwen3_nothink"
    path: str | None = None
    description: str | None = None


class LocalDatasetRequest(BaseModel):
    path: str = Field(min_length=1)
    formatting: Literal["alpaca", "sharegpt"] = "alpaca"
    name: str | None = None


class LocalModelRequest(BaseModel):
    path: str = Field(min_length=1)
    template: str = "qwen3_nothink"
    name: str | None = None


class CommonModelConfig(BaseModel):
    model_name_or_path: str = Field(min_length=1)
    finetuning_type: str = "lora"
    template: str = "qwen3_nothink"
    checkpoint_path: list[str] = Field(default_factory=list)
    quantization_bit: int | None = None
    quantization_method: str = "bnb"
    rope_scaling: str | None = None
    booster: Literal["auto", "flashattn2", "unsloth", "liger_kernel"] = "auto"


class TrainingJobRequest(CommonModelConfig):
    name: str | None = None
    dataset: str = Field(min_length=1)
    stage: str = "sft"
    adapter_name_or_path: list[str] = Field(default_factory=list)

    learning_rate: float = Field(default=1e-4, gt=0)
    num_train_epochs: float = Field(default=1.0, gt=0)
    per_device_train_batch_size: int = Field(default=1, ge=1)
    gradient_accumulation_steps: int = Field(default=8, ge=1)
    cutoff_len: int = Field(default=2048, ge=4)
    max_samples: int | None = Field(default=100, ge=1)

    compute_type: Literal["bf16", "fp16", "fp32", "pure_bf16"] = "bf16"
    lr_scheduler_type: str = "cosine"
    max_grad_norm: float = Field(default=1.0, ge=0)
    logging_steps: int = Field(default=1, ge=1)
    save_steps: int = Field(default=50, ge=1)
    warmup_steps: int = Field(default=0, ge=0)
    warmup_ratio: float | None = Field(default=0.1, ge=0, le=1)
    val_size: float = Field(default=0.0, ge=0, le=1)
    report_to: str = "none"

    packing: bool = False
    neat_packing: bool = False
    train_on_prompt: bool = False
    mask_history: bool = False
    resize_vocab: bool = False
    use_llama_pro: bool = False
    enable_thinking: bool = True

    lora_rank: int = Field(default=8, ge=1)
    lora_alpha: int = Field(default=16, ge=1)
    lora_dropout: float = Field(default=0.0, ge=0, le=1)
    loraplus_lr_ratio: float | None = Field(default=None, ge=0)
    create_new_adapter: bool = False
    use_rslora: bool = False
    use_dora: bool = False
    use_pissa: bool = False
    pissa_convert: bool = False
    lora_target: str = "all"
    additional_target: str | None = None
    neftune_alpha: float | None = Field(default=None, ge=0)

    pref_beta: float | None = Field(default=None, ge=0)
    pref_ftx: float | None = Field(default=None, ge=0)
    pref_loss: str | None = None
    reward_model: list[str] = Field(default_factory=list)
    ppo_score_norm: bool = False
    ppo_whiten_rewards: bool = False

    freeze_trainable_layers: int | None = None
    freeze_trainable_modules: str | None = None
    freeze_extra_modules: str | None = None

    freeze_vision_tower: bool | None = None
    freeze_multi_modal_projector: bool | None = None
    freeze_language_model: bool | None = None
    image_max_pixels: str | None = None
    image_min_pixels: str | None = None
    video_max_pixels: str | None = None
    video_min_pixels: str | None = None

    use_galore: bool = False
    galore_rank: int | None = None
    galore_update_interval: int | None = None
    galore_scale: float | None = None
    galore_target: str | None = None
    use_apollo: bool = False
    apollo_rank: int | None = None
    apollo_update_interval: int | None = None
    apollo_scale: float | None = None
    apollo_target: str | None = None
    use_badam: bool = False
    badam_mode: str | None = None
    badam_switch_mode: str | None = None
    badam_switch_interval: int | None = None
    badam_update_ratio: float | None = None

    use_swanlab: bool = False
    swanlab_project: str | None = "llamafactory"
    swanlab_run_name: str | None = None
    swanlab_workspace: str | None = None
    swanlab_api_key: str | None = None
    swanlab_mode: Literal["cloud", "local"] = "cloud"

    ds_stage: Literal["none", "2", "3"] = "none"
    ds_offload: bool = False
    extra_args: dict[str, Any] = Field(default_factory=dict)


class TrainingRequest(TrainingJobRequest):
    """Backward-compatible name used by the first MVP API."""


class EvaluationJobRequest(CommonModelConfig):
    model_name_or_path: str = Field(min_length=1)
    dataset: str = Field(min_length=1)
    predict: bool = True

    cutoff_len: int = Field(default=1024, ge=4)
    max_samples: int | None = Field(default=100000, ge=1)
    per_device_eval_batch_size: int = Field(default=2, ge=1)
    max_new_tokens: int = Field(default=512, ge=1)
    top_p: float = Field(default=0.7, gt=0, le=1)
    temperature: float = Field(default=0.95, gt=0)
    extra_args: dict[str, Any] = Field(default_factory=dict)


class ExportJobRequest(CommonModelConfig):
    adapter_name_or_path: list[str] = Field(default_factory=list)
    export_dir: str = Field(min_length=1)
    export_size: int = Field(default=5, ge=1)
    export_quantization_bit: int | None = None
    export_quantization_dataset: str | None = None
    export_device: Literal["cpu", "auto"] = "cpu"
    export_legacy_format: bool = False
    export_hub_model_id: str | None = None
    extra_args: dict[str, Any] = Field(default_factory=dict)


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobType(StrEnum):
    TRAIN = "train"
    EVAL = "eval"
    EXPORT = "export"


class TaskStatus(BaseModel):
    task_id: str
    name: str | None = None
    job_type: JobType = JobType.TRAIN
    status: JobStatus
    model_name_or_path: str | None = None
    dataset: str | None = None
    pid: int | None = None
    current_step: int | None = None
    total_steps: int | None = None
    percentage: float | None = None
    epoch: float | None = None
    loss: float | None = None
    message: str | None = None


class JobRecord(TaskStatus):
    request: Any
    yaml_path: str
    output_dir: str
    created_at: str
    updated_at: str
    return_code: int | None = None


class ProgressInfo(BaseModel):
    current_step: int | None = None
    total_steps: int | None = None
    percentage: float | None = None
    epoch: float | None = None
    loss: float | None = None


class MetricPoint(BaseModel):
    step: int | None = None
    total_steps: int | None = None
    percentage: float | None = None
    epoch: float | None = None
    loss: float | None = None
    eval_loss: float | None = None
    learning_rate: float | None = None
    elapsed_time: str | None = None
    remaining_time: str | None = None


class MetricsResponse(BaseModel):
    points: list[MetricPoint]


class LogsResponse(BaseModel):
    stdout: str = ""
    stderr: str = ""
    running_log: str = ""


class ArtifactInfo(BaseModel):
    name: str
    size: int
    media_type: str = "application/octet-stream"


class PreviewResponse(BaseModel):
    job_type: JobType
    command: str
    yaml: str | None = None
    args: dict[str, Any] | None = None
    warnings: list[str] = Field(default_factory=list)


class CapabilityResponse(BaseModel):
    training_stages: list[str]
    finetuning_types: list[str]
    templates: list[str]
    quantization_bits: list[str]
    quantization_methods: list[str]
    boosters: list[str]
    infer_backends: list[str]
    export_quantization_bits: list[str]


class ConfigSaveRequest(BaseModel):
    name: str = Field(pattern=r"^[A-Za-z0-9_.-]+$")
    kind: Literal["training", "evaluation", "export", "chat"]
    payload: dict[str, Any]


class ConfigInfo(BaseModel):
    name: str
    kind: str
