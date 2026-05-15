from fastapi.testclient import TestClient

from product.api.main import create_app
from product.api.storage import Workspace


def _client(tmp_path):
    app = create_app(workspace=Workspace(tmp_path), start_job_runner=False)
    return TestClient(app)


def test_openapi_exposes_ui_aligned_contracts(tmp_path):
    schema = _client(tmp_path).get("/openapi.json").json()

    assert "/api/v1/capabilities" in schema["paths"]
    assert "/api/v1/training/preview" in schema["paths"]
    assert "/api/v1/evaluation/preview" in schema["paths"]
    assert "/api/v1/evaluation/jobs" in schema["paths"]
    assert "/api/v1/exports/preview" in schema["paths"]
    assert "/api/v1/exports/jobs" in schema["paths"]
    assert "/api/v1/configs" in schema["paths"]
    assert "TrainingJobRequest" in schema["components"]["schemas"]
    assert "EvaluationJobRequest" in schema["components"]["schemas"]
    assert "ExportJobRequest" in schema["components"]["schemas"]
    assert "PreviewResponse" in schema["components"]["schemas"]


def test_capabilities_lists_core_webui_choices(tmp_path):
    response = _client(tmp_path).get("/api/v1/capabilities")

    assert response.status_code == 200
    data = response.json()["data"]
    assert "sft" in data["training_stages"]
    assert "lora" in data["finetuning_types"]
    assert "qwen3_nothink" in data["templates"]
    assert "huggingface" in data["infer_backends"]
    assert "none" in data["quantization_bits"]


def test_training_preview_returns_yaml_and_command_without_creating_job(tmp_path):
    client = _client(tmp_path)
    payload = {
        "model_name_or_path": "/models/qwen",
        "dataset": "alpaca_en_demo",
        "stage": "sft",
        "finetuning_type": "lora",
        "compute_type": "fp16",
        "save_steps": 20,
        "extra_args": {"optim": "adamw_torch"},
    }

    response = client.post("/api/v1/training/preview", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["job_type"] == "train"
    assert "llamafactory-cli train" in data["command"]
    assert "stage: sft" in data["yaml"]
    assert "fp16: true" in data["yaml"]
    assert "optim: adamw_torch" in data["yaml"]
    assert client.get("/api/v1/training/jobs").json()["data"] == []


def test_evaluation_preview_and_job_use_do_predict(tmp_path):
    client = _client(tmp_path)
    payload = {
        "model_name_or_path": "/models/qwen",
        "dataset": "alpaca_en_demo",
        "predict": True,
        "max_new_tokens": 64,
    }

    preview = client.post("/api/v1/evaluation/preview", json=payload)
    created = client.post("/api/v1/evaluation/jobs", json=payload)

    assert preview.status_code == 200
    assert "do_predict: true" in preview.json()["yaml"]
    assert created.status_code == 200
    assert created.json()["data"]["job_type"] == "eval"
    task_id = created.json()["data"]["task_id"]
    assert (tmp_path / "jobs" / task_id / "eval.yaml").is_file()


def test_export_preview_and_job_write_export_args(tmp_path):
    client = _client(tmp_path)
    payload = {
        "model_name_or_path": "/models/qwen",
        "finetuning_type": "lora",
        "adapter_name_or_path": ["/adapters/job1"],
        "template": "qwen3_nothink",
        "export_dir": str(tmp_path / "exports" / "qwen"),
        "export_size": 2,
    }

    preview = client.post("/api/v1/exports/preview", json=payload)
    created = client.post("/api/v1/exports/jobs", json=payload)

    assert preview.status_code == 200
    assert preview.json()["job_type"] == "export"
    assert "export_config.json" in preview.json()["command"]
    assert created.status_code == 200
    assert created.json()["data"]["job_type"] == "export"
    task_id = created.json()["data"]["task_id"]
    assert (tmp_path / "jobs" / task_id / "export_config.json").is_file()


def test_configs_can_be_saved_listed_and_loaded(tmp_path):
    client = _client(tmp_path)
    payload = {
        "name": "demo",
        "kind": "training",
        "payload": {"model_name_or_path": "/models/qwen", "dataset": "alpaca_en_demo"},
    }

    saved = client.post("/api/v1/configs", json=payload)
    listed = client.get("/api/v1/configs")
    loaded = client.get("/api/v1/configs/demo")

    assert saved.status_code == 200
    assert listed.json()["data"] == [{"name": "demo", "kind": "training"}]
    assert loaded.json()["data"]["payload"]["dataset"] == "alpaca_en_demo"


def test_training_job_exposes_config_and_output_artifacts(tmp_path):
    client = _client(tmp_path)
    payload = {
        "model_name_or_path": "/models/qwen",
        "dataset": "alpaca_en_demo",
        "output_dir": "train_demo",
    }

    created = client.post("/api/v1/training/jobs", json=payload)
    assert created.status_code == 200
    task_id = created.json()["data"]["task_id"]

    artifacts = client.get(f"/api/v1/training/jobs/{task_id}/artifacts")

    assert artifacts.status_code == 200
    names = {item["name"] for item in artifacts.json()["data"]}
    assert "train.yaml" in names
    assert "output.zip" in names
