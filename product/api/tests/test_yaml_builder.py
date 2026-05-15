import yaml

from product.api.schemas import EvaluationJobRequest, ExportJobRequest, TrainingJobRequest, TrainingRequest
from product.api.storage import Workspace
from product.api.yaml_builder import build_eval_yaml, build_export_args, build_training_yaml


def test_build_training_yaml_uses_request_values_and_job_paths(tmp_path):
    workspace = Workspace(tmp_path)
    request = TrainingRequest(
        model_name_or_path="Qwen/Qwen3-4B-Instruct-2507",
        dataset="uploaded_demo",
        template="qwen3_nothink",
        learning_rate=2e-4,
        num_train_epochs=2.0,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        cutoff_len=1024,
        max_samples=25,
        lora_rank=16,
        lora_alpha=32,
        lora_dropout=0.1,
    )

    yaml_text = build_training_yaml(request, workspace, "job_123", uploaded_dataset=True)
    config = yaml.safe_load(yaml_text)

    assert config["model_name_or_path"] == "Qwen/Qwen3-4B-Instruct-2507"
    assert config["stage"] == "sft"
    assert config["do_train"] is True
    assert config["finetuning_type"] == "lora"
    assert config["lora_rank"] == 16
    assert config["lora_alpha"] == 32
    assert config["lora_dropout"] == 0.1
    assert config["lora_target"] == "all"
    assert config["dataset"] == "uploaded_demo"
    assert config["dataset_dir"] == str(workspace.datasets_dir)
    assert config["template"] == "qwen3_nothink"
    assert config["output_dir"] == str(workspace.job_output_dir("job_123"))
    assert config["logging_steps"] == 1
    assert config["max_samples"] == 25
    assert config["bf16"] is True
    assert config["report_to"] == "none"


def test_build_training_yaml_uses_builtin_data_dir_for_builtin_dataset(tmp_path):
    workspace = Workspace(tmp_path)
    request = TrainingRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo")

    yaml_text = build_training_yaml(request, workspace, "job_123", uploaded_dataset=False)
    config = yaml.safe_load(yaml_text)

    assert config["dataset_dir"] == "data"
    assert config["template"] == "qwen3_nothink"
    assert config["max_samples"] == 100
    assert config["num_train_epochs"] == 1.0


def test_build_training_yaml_maps_extended_webui_fields(tmp_path):
    workspace = Workspace(tmp_path)
    request = TrainingJobRequest(
        model_name_or_path="/models/qwen",
        dataset="alpaca_en_demo",
        compute_type="fp16",
        lr_scheduler_type="linear",
        max_grad_norm=0.5,
        logging_steps=3,
        save_steps=20,
        warmup_steps=5,
        val_size=0.1,
        packing=True,
        train_on_prompt=True,
        quantization_bit=4,
        quantization_method="bnb",
        booster="flashattn2",
        lora_target="q_proj,v_proj",
        use_rslora=True,
        extra_args={"optim": "adamw_torch"},
    )

    yaml_text = build_training_yaml(request, workspace, "job_123", uploaded_dataset=False)
    config = yaml.safe_load(yaml_text)

    assert config["fp16"] is True
    assert "bf16" not in config
    assert config["lr_scheduler_type"] == "linear"
    assert config["max_grad_norm"] == 0.5
    assert config["logging_steps"] == 3
    assert config["save_steps"] == 20
    assert config["warmup_steps"] == 5
    assert config["val_size"] == 0.1
    assert config["eval_strategy"] == "steps"
    assert config["packing"] is True
    assert config["train_on_prompt"] is True
    assert config["quantization_bit"] == 4
    assert config["quantization_method"] == "bnb"
    assert config["flash_attn"] == "fa2"
    assert config["lora_target"] == "q_proj,v_proj"
    assert config["use_rslora"] is True
    assert config["optim"] == "adamw_torch"
    assert config["adapter_name_or_path"] is None


def test_build_training_yaml_includes_neftune_swanlab_and_pissa_fields(tmp_path):
    workspace = Workspace(tmp_path)
    request = TrainingJobRequest(
        model_name_or_path="/models/qwen",
        dataset="alpaca_en_demo",
        neftune_alpha=0.7,
        use_pissa=True,
        use_swanlab=True,
        swanlab_project="demo-project",
        swanlab_run_name="run-001",
        swanlab_workspace="demo-workspace",
        swanlab_api_key="token-123",
        swanlab_mode="local",
    )

    yaml_text = build_training_yaml(request, workspace, "job_456", uploaded_dataset=False)
    config = yaml.safe_load(yaml_text)

    assert config["neftune_noise_alpha"] == 0.7
    assert config["pissa_init"] is True
    assert config["pissa_convert"] is True
    assert config["use_swanlab"] is True
    assert config["swanlab_project"] == "demo-project"
    assert config["swanlab_run_name"] == "run-001"
    assert config["swanlab_workspace"] == "demo-workspace"
    assert config["swanlab_api_key"] == "token-123"
    assert config["swanlab_mode"] == "local"


def test_build_eval_yaml_supports_predict_and_eval_modes(tmp_path):
    workspace = Workspace(tmp_path)
    predict_request = EvaluationJobRequest(
        model_name_or_path="/models/qwen",
        dataset="alpaca_en_demo",
        predict=True,
        max_new_tokens=64,
        top_p=0.8,
        temperature=0.7,
    )
    eval_request = EvaluationJobRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo", predict=False)

    predict_config = yaml.safe_load(build_eval_yaml(predict_request, workspace, "job_123", uploaded_dataset=False))
    eval_config = yaml.safe_load(build_eval_yaml(eval_request, workspace, "job_456", uploaded_dataset=False))

    assert predict_config["do_predict"] is True
    assert "do_eval" not in predict_config
    assert predict_config["eval_dataset"] == "alpaca_en_demo"
    assert predict_config["max_new_tokens"] == 64
    assert predict_config["output_dir"] == str(workspace.job_output_dir("job_123"))
    assert eval_config["do_eval"] is True
    assert "do_predict" not in eval_config


def test_build_export_args_serializes_adapter_list_and_extra_args(tmp_path):
    request = ExportJobRequest(
        model_name_or_path="/models/qwen",
        finetuning_type="lora",
        adapter_name_or_path=["/adapters/a", "/adapters/b"],
        export_dir=str(tmp_path / "exported"),
        export_quantization_bit=4,
        export_quantization_dataset="data/c4_demo.jsonl",
        extra_args={"push_to_hub": False},
    )

    args = build_export_args(request)

    assert args["adapter_name_or_path"] == "/adapters/a,/adapters/b"
    assert args["export_quantization_bit"] == 4
    assert args["export_quantization_dataset"] == "data/c4_demo.jsonl"
    assert args["push_to_hub"] is False
