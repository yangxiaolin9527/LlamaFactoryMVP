import pytest

from product.api.storage import UnsafeArtifactError, Workspace


def test_resolve_artifact_allows_known_job_files(tmp_path):
    workspace = Workspace(tmp_path)
    job_dir = workspace.job_dir("job_1")
    job_dir.mkdir(parents=True)
    (job_dir / "train.yaml").write_text("model_name_or_path: qwen", encoding="utf-8")

    artifact = workspace.resolve_artifact("job_1", "train.yaml")

    assert artifact.path == job_dir / "train.yaml"
    assert artifact.filename == "train.yaml"


@pytest.mark.parametrize("artifact_name", ["../train.yaml", "unknown.txt", "output/adapter.bin"])
def test_resolve_artifact_rejects_unsafe_or_unknown_names(tmp_path, artifact_name):
    workspace = Workspace(tmp_path)
    workspace.job_dir("job_1").mkdir(parents=True)

    with pytest.raises(UnsafeArtifactError):
        workspace.resolve_artifact("job_1", artifact_name)


def test_output_zip_artifact_is_created_from_output_dir(tmp_path):
    workspace = Workspace(tmp_path)
    output_dir = workspace.job_output_dir("job_1")
    output_dir.mkdir(parents=True)
    (output_dir / "adapter_config.json").write_text("{}", encoding="utf-8")

    artifact = workspace.resolve_artifact("job_1", "output.zip")

    assert artifact.path.is_file()
    assert artifact.filename == "output.zip"
    assert artifact.media_type == "application/zip"
