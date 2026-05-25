from __future__ import annotations

import json
import re
import uuid
from pathlib import Path
from typing import Any, Literal

from .schemas import DatasetInfo
from .storage import Workspace


class InvalidDatasetError(ValueError):
    pass


class DatasetService:
    def __init__(self, workspace: Workspace, builtin_data_dir: Path | str = "data") -> None:
        self.workspace = workspace
        self.builtin_data_dir = Path(builtin_data_dir)
        self.uploaded_info_path = self.workspace.datasets_dir / "dataset_info.json"

    def list_datasets(self) -> list[DatasetInfo]:
        datasets: list[DatasetInfo] = []
        builtin_info_path = self.builtin_data_dir / "dataset_info.json"
        if builtin_info_path.is_file():
            info = json.loads(builtin_info_path.read_text(encoding="utf-8"))
            for dataset_id, meta in info.items():
                file_name = meta.get("file_name")
                if file_name and (self.builtin_data_dir / file_name).exists():
                    datasets.append(
                        DatasetInfo(
                            id=dataset_id,
                            name=dataset_id,
                            source="builtin",
                            formatting=meta.get("formatting", "alpaca"),
                            file_name=file_name,
                            example_count=meta.get("num_samples"),
                        )
                    )

        uploaded_info = self._read_uploaded_info()
        for dataset_id, meta in uploaded_info.items():
            datasets.append(
                DatasetInfo(
                    id=dataset_id,
                    name=meta.get("name", dataset_id),
                    source="uploaded",
                    formatting=meta.get("formatting", "alpaca"),
                    file_name=meta.get("file_name"),
                    example_count=meta.get("num_samples"),
                )
            )

        return datasets

    def is_uploaded_dataset(self, dataset_id: str) -> bool:
        return dataset_id in self._read_uploaded_info()

    def register_local_dataset(
        self,
        path: str,
        formatting: Literal["alpaca", "sharegpt"] = "alpaca",
        name: str | None = None,
    ) -> DatasetInfo:
        file_path = Path(path).expanduser().resolve()
        if not file_path.is_file():
            raise InvalidDatasetError("Path must be an existing JSON file.")
        if not file_path.suffix.lower() == ".json":
            raise InvalidDatasetError("Only .json files are supported.")

        try:
            payload = json.loads(file_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as err:
            raise InvalidDatasetError(f"Invalid JSON: {err}") from err
        except UnicodeDecodeError as err:
            raise InvalidDatasetError("Dataset must be UTF-8 encoded.") from err

        if formatting == "alpaca":
            self._validate_alpaca_payload(payload)
        elif formatting == "sharegpt":
            self._validate_sharegpt_payload(payload)

        safe_name = name or file_path.stem
        dataset_id = f"local_{self._safe_stem(safe_name)}_{uuid.uuid4().hex[:8]}"

        # Copy the file into workspace datasets directory
        dest_dir = self.workspace.datasets_dir / "local"
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / f"{dataset_id}.json"
        dest_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        uploaded_info = self._read_uploaded_info()
        uploaded_info[dataset_id] = {
            "name": safe_name,
            "file_name": f"local/{dataset_id}.json",
            "formatting": formatting,
            "num_samples": len(payload),
        }
        self.workspace.write_json(self.uploaded_info_path, uploaded_info)

        return DatasetInfo(
            id=dataset_id,
            name=safe_name,
            source="uploaded",
            formatting=formatting,
            file_name=f"local/{dataset_id}.json",
            example_count=len(payload),
        )

    def save_uploaded_dataset(
        self,
        filename: str,
        content: bytes,
        formatting: Literal["alpaca", "sharegpt"] = "alpaca",
    ) -> DatasetInfo:
        if not filename.lower().endswith(".json"):
            raise InvalidDatasetError("Only .json files are supported.")

        try:
            payload = json.loads(content.decode("utf-8"))
        except UnicodeDecodeError as err:
            raise InvalidDatasetError("Dataset must be UTF-8 encoded JSON.") from err
        except json.JSONDecodeError as err:
            raise InvalidDatasetError(f"Invalid JSON: {err.msg}") from err

        if formatting == "alpaca":
            self._validate_alpaca_payload(payload)
            columns = {
                "prompt": "instruction",
                "query": "input",
                "response": "output",
                "system": "system",
            }
            extra_meta: dict[str, Any] = {}
        elif formatting == "sharegpt":
            self._validate_sharegpt_payload(payload)
            columns = {
                "messages": "conversations",
                "system": "system",
                "tools": "tools",
            }
            extra_meta = {
                "tags": {
                    "role_tag": "from",
                    "content_tag": "value",
                    "user_tag": "human",
                    "assistant_tag": "gpt",
                    "observation_tag": "observation",
                    "function_tag": "function_call",
                    "system_tag": "system",
                }
            }
        else:
            raise InvalidDatasetError("Unsupported dataset formatting.")

        safe_stem = self._safe_stem(filename)
        dataset_id = f"uploaded_{safe_stem}_{uuid.uuid4().hex[:8]}"
        stored_name = f"{dataset_id}.json"
        relative_name = f"uploaded/{stored_name}"
        target = self.workspace.datasets_dir / relative_name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        uploaded_info = self._read_uploaded_info()
        uploaded_info[dataset_id] = {
            "name": dataset_id,
            "file_name": relative_name,
            "formatting": formatting,
            "num_samples": len(payload),
            "columns": columns,
            **extra_meta,
        }
        self.workspace.write_json(self.uploaded_info_path, uploaded_info)

        return DatasetInfo(
            id=dataset_id,
            name=dataset_id,
            source="uploaded",
            formatting=formatting,
            file_name=relative_name,
            example_count=len(payload),
        )

    def _read_uploaded_info(self) -> dict[str, Any]:
        return self.workspace.read_json(self.uploaded_info_path, default={})

    def _safe_stem(self, filename: str) -> str:
        stem = Path(filename).stem.lower()
        stem = re.sub(r"[^a-z0-9_-]+", "-", stem).strip("-_")
        return stem or "dataset"

    def _validate_alpaca_payload(self, payload: Any) -> None:
        if not isinstance(payload, list):
            raise InvalidDatasetError("Dataset must be a top-level JSON array.")
        if not payload:
            raise InvalidDatasetError("Dataset must contain at least one example.")

        for index, item in enumerate(payload):
            if not isinstance(item, dict):
                raise InvalidDatasetError(f"Example {index} must be an object.")
            instruction = item.get("instruction")
            output = item.get("output")
            if not isinstance(instruction, str) or not instruction.strip():
                raise InvalidDatasetError(f"Example {index} must contain a non-empty instruction.")
            if not isinstance(output, str) or not output.strip():
                raise InvalidDatasetError(f"Example {index} must contain a non-empty output.")
            for optional_key in ("input", "system"):
                if optional_key in item and not isinstance(item[optional_key], str):
                    raise InvalidDatasetError(f"Example {index} field {optional_key} must be a string.")

    def _validate_sharegpt_payload(self, payload: Any) -> None:
        if not isinstance(payload, list):
            raise InvalidDatasetError("Dataset must be a top-level JSON array.")
        if not payload:
            raise InvalidDatasetError("Dataset must contain at least one example.")

        for index, item in enumerate(payload):
            if not isinstance(item, dict):
                raise InvalidDatasetError(f"Example {index} must be an object.")
            conversations = item.get("conversations")
            if not isinstance(conversations, list) or len(conversations) < 2:
                raise InvalidDatasetError(f"Example {index} must contain at least one human and gpt message.")
            roles = []
            for message_index, message in enumerate(conversations):
                if not isinstance(message, dict):
                    raise InvalidDatasetError(f"Example {index} message {message_index} must be an object.")
                role = message.get("from")
                value = message.get("value")
                if not isinstance(role, str) or not role.strip():
                    raise InvalidDatasetError(f"Example {index} message {message_index} must contain from.")
                if not isinstance(value, str) or not value.strip():
                    raise InvalidDatasetError(f"Example {index} message {message_index} must contain value.")
                roles.append(role)
            if "human" not in roles or "gpt" not in roles:
                raise InvalidDatasetError(f"Example {index} must contain human and gpt messages.")
            for optional_key in ("system", "tools"):
                if optional_key in item and not isinstance(item[optional_key], str):
                    raise InvalidDatasetError(f"Example {index} field {optional_key} must be a string.")
