from __future__ import annotations

import re
import uuid
import zipfile
from pathlib import Path
from typing import Any

from .schemas import ModelInfo
from .storage import Workspace


class InvalidModelError(ValueError):
    pass


class ModelService:
    def __init__(self, workspace: Workspace) -> None:
        self.workspace = workspace
        self.model_info_path = self.workspace.models_dir / "model_info.json"

    def list_models(self) -> list[ModelInfo]:
        models = [
            ModelInfo(
                id="Qwen/Qwen3-4B-Instruct-2507",
                name="Qwen3 4B Instruct",
                source="recommended",
                template="qwen3_nothink",
                description="HuggingFace model id. LLaMAFactory/Transformers will download it if not cached.",
            ),
            ModelInfo(
                id="Qwen/Qwen2.5-1.5B-Instruct",
                name="Qwen2.5 1.5B Instruct",
                source="recommended",
                template="qwen",
                description="Smaller Qwen instruct model for lower-resource experiments.",
            ),
            ModelInfo(
                id="meta-llama/Llama-3.2-1B-Instruct",
                name="Llama 3.2 1B Instruct",
                source="recommended",
                template="llama3",
                description="Small Llama instruct model. Requires HuggingFace access if gated.",
            ),
        ]
        for model_id, meta in self._read_model_info().items():
            models.append(
                ModelInfo(
                    id=model_id,
                    name=meta.get("name", model_id),
                    source=meta.get("source", "local"),
                    template=meta.get("template", "qwen3_nothink"),
                    path=meta.get("path"),
                    description=meta.get("description"),
                )
            )
        return models

    def register_local_model(self, path: str, template: str, name: str | None = None) -> ModelInfo:
        model_path = Path(path).expanduser().resolve()
        if not model_path.is_dir():
            raise InvalidModelError("Model path must be an existing directory.")
        self._validate_model_dir(model_path)

        model_id = f"local_{self._safe_stem(name or model_path.name)}_{uuid.uuid4().hex[:8]}"
        model = ModelInfo(
            id=model_id,
            name=name or model_path.name,
            source="local",
            template=template,
            path=str(model_path),
            description="Local model directory registered by the product UI.",
        )
        self._upsert(model)
        return model

    def save_uploaded_model(self, filename: str, content: bytes, template: str) -> ModelInfo:
        if not filename.lower().endswith(".zip"):
            raise InvalidModelError("Only .zip model uploads are supported.")

        model_id = f"uploaded_{self._safe_stem(filename)}_{uuid.uuid4().hex[:8]}"
        target_dir = self.workspace.models_dir / model_id
        target_dir.mkdir(parents=True, exist_ok=False)

        zip_path = self.workspace.models_dir / "uploaded" / f"{model_id}.zip"
        zip_path.write_bytes(content)
        try:
            with zipfile.ZipFile(zip_path) as archive:
                self._extract_zip_safely(archive, target_dir)
        except zipfile.BadZipFile as err:
            raise InvalidModelError("Uploaded model must be a valid zip file.") from err

        self._validate_model_dir(target_dir)
        model = ModelInfo(
            id=model_id,
            name=Path(filename).stem,
            source="uploaded",
            template=template,
            path=str(target_dir.resolve()),
            description="Model directory uploaded as a zip file.",
        )
        self._upsert(model)
        return model

    def resolve_model_path(self, model_id_or_path: str) -> str:
        model = self._read_model_info().get(model_id_or_path)
        if model and model.get("path"):
            return str(model["path"])
        return model_id_or_path

    def _read_model_info(self) -> dict[str, Any]:
        return self.workspace.read_json(self.model_info_path, default={})

    def _upsert(self, model: ModelInfo) -> None:
        info = self._read_model_info()
        info[model.id] = model.model_dump(exclude_none=True)
        self.workspace.write_json(self.model_info_path, info)

    def _validate_model_dir(self, model_path: Path) -> None:
        if not (model_path / "config.json").is_file():
            raise InvalidModelError("Model directory must contain config.json.")

    def _extract_zip_safely(self, archive: zipfile.ZipFile, target_dir: Path) -> None:
        root = target_dir.resolve()
        for member in archive.infolist():
            member_path = Path(member.filename)
            if member_path.is_absolute() or ".." in member_path.parts:
                raise InvalidModelError("Model zip contains an unsafe path.")
            destination = (target_dir / member.filename).resolve()
            if not destination.is_relative_to(root):
                raise InvalidModelError("Model zip contains an unsafe path.")
            archive.extract(member, target_dir)

    def _safe_stem(self, value: str) -> str:
        stem = Path(value).stem.lower()
        stem = re.sub(r"[^a-z0-9_-]+", "-", stem).strip("-_")
        return stem or "model"
