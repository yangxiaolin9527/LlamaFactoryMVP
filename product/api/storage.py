from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class UnsafeArtifactError(ValueError):
    pass


@dataclass(frozen=True)
class Artifact:
    path: Path
    filename: str
    media_type: str = "application/octet-stream"


class Workspace:
    def __init__(self, root: Path | str | None = None) -> None:
        if root is None:
            root = Path(__file__).resolve().parents[1] / "workspace"

        self.root = Path(root).resolve()
        self.datasets_dir = self.root / "datasets"
        self.models_dir = self.root / "models"
        self.jobs_dir = self.root / "jobs"
        self.tmp_dir = self.root / "tmp"
        self.ensure()

    def ensure(self) -> None:
        self.datasets_dir.mkdir(parents=True, exist_ok=True)
        (self.datasets_dir / "uploaded").mkdir(parents=True, exist_ok=True)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        (self.models_dir / "uploaded").mkdir(parents=True, exist_ok=True)
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        self.tmp_dir.mkdir(parents=True, exist_ok=True)

    def job_dir(self, task_id: str) -> Path:
        return self.jobs_dir / task_id

    def job_output_dir(self, task_id: str) -> Path:
        return self.job_dir(task_id) / "output"

    def job_status_path(self, task_id: str) -> Path:
        return self.job_dir(task_id) / "status.json"

    def job_request_path(self, task_id: str) -> Path:
        return self.job_dir(task_id) / "request.json"

    def job_yaml_path(self, task_id: str) -> Path:
        return self.job_dir(task_id) / "train.yaml"

    def job_eval_yaml_path(self, task_id: str) -> Path:
        return self.job_dir(task_id) / "eval.yaml"

    def job_export_config_path(self, task_id: str) -> Path:
        return self.job_dir(task_id) / "export_config.json"

    def write_json(self, path: Path, data: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_suffix(path.suffix + ".tmp")
        tmp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_path.replace(path)

    def read_json(self, path: Path, default: dict[str, Any] | None = None) -> dict[str, Any]:
        if not path.is_file():
            return {} if default is None else default
        return json.loads(path.read_text(encoding="utf-8"))

    def read_tail(self, path: Path, max_chars: int = 20000) -> str:
        if not path.is_file():
            return ""
        return path.read_text(encoding="utf-8", errors="replace")[-max_chars:]

    def resolve_artifact(self, task_id: str, artifact_name: str) -> Artifact:
        if "/" in artifact_name or "\\" in artifact_name or artifact_name.startswith("."):
            raise UnsafeArtifactError("Unsafe artifact name.")

        job_dir = self.job_dir(task_id).resolve()
        output_dir = self.job_output_dir(task_id)
        mapping = {
            "train.yaml": (job_dir / "train.yaml", "text/yaml"),
            "eval.yaml": (job_dir / "eval.yaml", "text/yaml"),
            "export_config.json": (job_dir / "export_config.json", "application/json"),
            "stdout.log": (job_dir / "stdout.log", "text/plain"),
            "stderr.log": (job_dir / "stderr.log", "text/plain"),
            "running_log.txt": (output_dir / "running_log.txt", "text/plain"),
            "trainer_log.jsonl": (output_dir / "trainer_log.jsonl", "application/x-ndjson"),
        }

        if artifact_name == "output.zip":
            archive_base = self.tmp_dir / f"{task_id}-output"
            archive_path = archive_base.with_suffix(".zip")
            if archive_path.exists():
                archive_path.unlink()
            if not output_dir.is_dir():
                raise UnsafeArtifactError("Output directory is not available.")
            shutil.make_archive(str(archive_base), "zip", output_dir)
            return Artifact(archive_path.resolve(), "output.zip", "application/zip")

        if artifact_name not in mapping:
            raise UnsafeArtifactError("Unknown artifact.")

        path, media_type = mapping[artifact_name]
        resolved_path = path.resolve()
        if not resolved_path.is_file() or not resolved_path.is_relative_to(job_dir):
            raise UnsafeArtifactError("Artifact is not available.")
        return Artifact(resolved_path, artifact_name, media_type)
