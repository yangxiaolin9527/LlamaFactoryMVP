import zipfile

from product.api.models import InvalidModelError, ModelService
from product.api.storage import Workspace


def test_register_local_model_writes_model_info(tmp_path):
    workspace = Workspace(tmp_path)
    model_dir = tmp_path / "models" / "qwen"
    model_dir.mkdir(parents=True)
    (model_dir / "config.json").write_text("{}", encoding="utf-8")

    service = ModelService(workspace)
    model = service.register_local_model(str(model_dir), template="qwen3_nothink", name="qwen local")

    assert model.id.startswith("local_")
    assert model.source == "local"
    assert model.path == str(model_dir.resolve())
    assert service.list_models()[-1].id == model.id


def test_register_local_model_rejects_missing_config(tmp_path):
    service = ModelService(Workspace(tmp_path))
    model_dir = tmp_path / "models" / "broken"
    model_dir.mkdir(parents=True)

    try:
        service.register_local_model(str(model_dir), template="qwen3_nothink")
    except InvalidModelError as exc:
        assert "config.json" in str(exc)
    else:
        raise AssertionError("expected InvalidModelError")


def test_save_uploaded_model_zip_extracts_to_workspace(tmp_path):
    workspace = Workspace(tmp_path)
    zip_path = tmp_path / "model.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("config.json", "{}")
        archive.writestr("tokenizer.json", "{}")

    service = ModelService(workspace)
    model = service.save_uploaded_model("model.zip", zip_path.read_bytes(), template="qwen3_nothink")

    assert model.source == "uploaded"
    assert model.path is not None
    assert (workspace.models_dir / "uploaded").is_dir()
    assert (workspace.models_dir / "model_info.json").is_file()
    assert (workspace.models_dir / model.id / "config.json").is_file()
