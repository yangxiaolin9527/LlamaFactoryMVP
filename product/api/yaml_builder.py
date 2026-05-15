from __future__ import annotations

import json
from collections.abc import Mapping

import yaml

from .schemas import EvaluationJobRequest, ExportJobRequest, TrainingJobRequest
from .storage import Workspace


def _merge_extra_args(config: dict, extra_args: Mapping[str, object]) -> dict:
    merged = dict(config)
    for key, value in extra_args.items():
        merged[key] = value
    return merged


def _compute_dtype_fields(request: TrainingJobRequest) -> dict[str, bool]:
    if request.compute_type == "fp16":
        return {"fp16": True}
    if request.compute_type == "fp32":
        return {"fp16": False, "bf16": False}
    if request.compute_type == "pure_bf16":
        return {"pure_bf16": True}
    return {"bf16": True}


def _base_model_config(request: TrainingJobRequest) -> dict:
    return {
        "model_name_or_path": request.model_name_or_path,
        "trust_remote_code": True,
        "finetuning_type": request.finetuning_type,
        "template": request.template,
        "adapter_name_or_path": ",".join(request.adapter_name_or_path) if request.adapter_name_or_path else None,
        "quantization_bit": request.quantization_bit,
        "quantization_method": request.quantization_method,
        "rope_scaling": request.rope_scaling,
        "flash_attn": "fa2" if request.booster == "flashattn2" else "auto",
        "use_unsloth": request.booster == "unsloth",
        "enable_liger_kernel": request.booster == "liger_kernel",
    }


def build_training_yaml(
    request: TrainingJobRequest,
    workspace: Workspace,
    task_id: str,
    uploaded_dataset: bool,
) -> str:
    config = {
        **_base_model_config(request),
        "stage": request.stage,
        "do_train": True,
        "dataset": request.dataset,
        "dataset_dir": str(workspace.datasets_dir) if uploaded_dataset else "data",
        "output_dir": str(workspace.job_output_dir(task_id)),
        "per_device_train_batch_size": request.per_device_train_batch_size,
        "gradient_accumulation_steps": request.gradient_accumulation_steps,
        "learning_rate": request.learning_rate,
        "num_train_epochs": request.num_train_epochs,
        "cutoff_len": request.cutoff_len,
        "max_samples": request.max_samples,
        "lr_scheduler_type": request.lr_scheduler_type,
        "max_grad_norm": request.max_grad_norm,
        "logging_steps": request.logging_steps,
        "save_steps": request.save_steps,
        "warmup_steps": request.warmup_steps,
        "warmup_ratio": request.warmup_ratio,
        "val_size": request.val_size,
        "report_to": request.report_to,
        "plot_loss": True,
        "overwrite_output_dir": True,
        "save_only_model": False,
    }

    if request.val_size and request.val_size > 0:
        config["eval_strategy"] = "steps"
        config["eval_steps"] = request.save_steps
        config["per_device_eval_batch_size"] = request.per_device_train_batch_size

    config.update(_compute_dtype_fields(request))

    if request.packing:
        config["packing"] = True
    if request.neat_packing:
        config["neat_packing"] = True
    if request.train_on_prompt:
        config["train_on_prompt"] = True
    if request.mask_history:
        config["mask_history"] = True
    if request.resize_vocab:
        config["resize_vocab"] = True
    if request.use_llama_pro:
        config["use_llama_pro"] = True
    if request.enable_thinking is not None:
        config["enable_thinking"] = request.enable_thinking

    if request.lora_target:
        config.update(
            {
                "lora_rank": request.lora_rank,
                "lora_alpha": request.lora_alpha,
                "lora_dropout": request.lora_dropout,
                "lora_target": request.lora_target,
            }
        )
    if request.loraplus_lr_ratio is not None:
        config["loraplus_lr_ratio"] = request.loraplus_lr_ratio
    if request.create_new_adapter:
        config["create_new_adapter"] = True
    if request.use_rslora:
        config["use_rslora"] = True
    if request.use_dora:
        config["use_dora"] = True
    if request.neftune_alpha is not None:
        config["neftune_noise_alpha"] = request.neftune_alpha
    if request.use_pissa:
        config["pissa_init"] = True
        config["pissa_convert"] = True
    elif request.pissa_convert:
        config["pissa_convert"] = True
    if request.additional_target:
        config["additional_target"] = request.additional_target

    if request.pref_beta is not None:
        config["pref_beta"] = request.pref_beta
    if request.pref_ftx is not None:
        config["pref_ftx"] = request.pref_ftx
    if request.pref_loss:
        config["pref_loss"] = request.pref_loss
    if request.reward_model:
        config["reward_model"] = request.reward_model
    if request.ppo_score_norm:
        config["ppo_score_norm"] = True
    if request.ppo_whiten_rewards:
        config["ppo_whiten_rewards"] = True

    if request.freeze_trainable_layers is not None:
        config["freeze_trainable_layers"] = request.freeze_trainable_layers
    if request.freeze_trainable_modules:
        config["freeze_trainable_modules"] = request.freeze_trainable_modules
    if request.freeze_extra_modules:
        config["freeze_extra_modules"] = request.freeze_extra_modules
    if request.freeze_vision_tower is not None:
        config["freeze_vision_tower"] = request.freeze_vision_tower
    if request.freeze_multi_modal_projector is not None:
        config["freeze_multi_modal_projector"] = request.freeze_multi_modal_projector
    if request.freeze_language_model is not None:
        config["freeze_language_model"] = request.freeze_language_model
    if request.image_max_pixels:
        config["image_max_pixels"] = request.image_max_pixels
    if request.image_min_pixels:
        config["image_min_pixels"] = request.image_min_pixels
    if request.video_max_pixels:
        config["video_max_pixels"] = request.video_max_pixels
    if request.video_min_pixels:
        config["video_min_pixels"] = request.video_min_pixels

    if request.use_galore:
        config["use_galore"] = True
        for field in ("galore_rank", "galore_update_interval", "galore_scale", "galore_target"):
            value = getattr(request, field)
            if value is not None:
                config[field] = value
    if request.use_apollo:
        config["use_apollo"] = True
        for field in ("apollo_rank", "apollo_update_interval", "apollo_scale", "apollo_target"):
            value = getattr(request, field)
            if value is not None:
                config[field] = value
    if request.use_badam:
        config["use_badam"] = True
        for field in ("badam_mode", "badam_switch_mode", "badam_switch_interval", "badam_update_ratio"):
            value = getattr(request, field)
            if value is not None:
                config[field] = value

    if request.use_swanlab:
        config["use_swanlab"] = True
        if request.swanlab_project is not None:
            config["swanlab_project"] = request.swanlab_project
        if request.swanlab_run_name is not None:
            config["swanlab_run_name"] = request.swanlab_run_name
        if request.swanlab_workspace is not None:
            config["swanlab_workspace"] = request.swanlab_workspace
        if request.swanlab_api_key is not None:
            config["swanlab_api_key"] = request.swanlab_api_key
        if request.swanlab_mode is not None:
            config["swanlab_mode"] = request.swanlab_mode

    if request.ds_stage != "none":
        config["deepspeed"] = f"ds_z{request.ds_stage}_{'offload_' if request.ds_offload else ''}config.json"

    config = _merge_extra_args(config, request.extra_args)
    return yaml.safe_dump(config, sort_keys=False, allow_unicode=True)


def build_eval_yaml(
    request: EvaluationJobRequest,
    workspace: Workspace,
    task_id: str,
    uploaded_dataset: bool,
) -> str:
    config = {
        "model_name_or_path": request.model_name_or_path,
        "trust_remote_code": True,
        "finetuning_type": request.finetuning_type,
        "template": request.template,
        "eval_dataset": request.dataset,
        "dataset_dir": str(workspace.datasets_dir) if uploaded_dataset else "data",
        "cutoff_len": request.cutoff_len,
        "max_samples": request.max_samples,
        "per_device_eval_batch_size": request.per_device_eval_batch_size,
        "max_new_tokens": request.max_new_tokens,
        "top_p": request.top_p,
        "temperature": request.temperature,
        "output_dir": str(workspace.job_output_dir(task_id)),
        "report_to": "none",
        "predict_with_generate": True,
    }
    config["do_predict" if request.predict else "do_eval"] = True
    config = _merge_extra_args(config, request.extra_args)
    return yaml.safe_dump(config, sort_keys=False, allow_unicode=True)


def build_export_args(request: ExportJobRequest) -> dict:
    args = {
        "model_name_or_path": request.model_name_or_path,
        "finetuning_type": request.finetuning_type,
        "template": request.template,
        "export_dir": request.export_dir,
        "export_size": request.export_size,
        "export_quantization_bit": request.export_quantization_bit,
        "export_quantization_dataset": request.export_quantization_dataset,
        "export_device": request.export_device,
        "export_legacy_format": request.export_legacy_format,
        "export_hub_model_id": request.export_hub_model_id,
        "adapter_name_or_path": ",".join(request.adapter_name_or_path) if request.adapter_name_or_path else None,
        "trust_remote_code": True,
    }
    return _merge_extra_args(args, request.extra_args)


def build_export_config_json(request: ExportJobRequest) -> str:
    return json.dumps(build_export_args(request), ensure_ascii=False, indent=2)


def format_preview_command(job_type: str, args_or_yaml: str) -> str:
    if job_type == "export":
        return f"export_model({args_or_yaml})"
    return f"llamafactory-cli train {args_or_yaml}"
