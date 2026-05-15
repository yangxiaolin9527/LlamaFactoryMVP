import json

import pytest

from product.api.datasets import DatasetService, InvalidDatasetError
from product.api.storage import Workspace


def test_upload_alpaca_dataset_writes_file_and_dataset_info(tmp_path):
    workspace = Workspace(tmp_path)
    service = DatasetService(workspace, builtin_data_dir=tmp_path / "missing-data")
    payload = [
        {"instruction": "Say hello", "input": "", "output": "Hello"},
        {"instruction": "Say bye", "output": "Bye", "system": "Be concise"},
    ]

    dataset = service.save_uploaded_dataset("demo.json", json.dumps(payload).encode("utf-8"))

    assert dataset.id.startswith("uploaded_")
    assert dataset.source == "uploaded"
    assert dataset.example_count == 2
    assert (workspace.datasets_dir / "uploaded" / f"{dataset.id}.json").is_file()

    dataset_info = json.loads((workspace.datasets_dir / "dataset_info.json").read_text(encoding="utf-8"))
    assert dataset_info[dataset.id]["file_name"] == f"uploaded/{dataset.id}.json"
    assert dataset_info[dataset.id]["columns"] == {
        "prompt": "instruction",
        "query": "input",
        "response": "output",
        "system": "system",
    }
    assert dataset_info[dataset.id]["formatting"] == "alpaca"


@pytest.mark.parametrize(
    ("filename", "content", "message"),
    [
        ("demo.txt", b"[]", "Only .json files are supported"),
        ("demo.json", b"{bad json", "Invalid JSON"),
        ("demo.json", b'{"instruction": "x"}', "top-level JSON array"),
        ("demo.json", b'[{"instruction": "x"}]', "non-empty output"),
    ],
)
def test_upload_alpaca_dataset_rejects_invalid_inputs(tmp_path, filename, content, message):
    service = DatasetService(Workspace(tmp_path), builtin_data_dir=tmp_path / "missing-data")

    with pytest.raises(InvalidDatasetError, match=message):
        service.save_uploaded_dataset(filename, content)


def test_upload_sharegpt_dataset_writes_formatting_and_tags(tmp_path):
    workspace = Workspace(tmp_path)
    service = DatasetService(workspace, builtin_data_dir=tmp_path / "missing-data")
    payload = [
        {
            "conversations": [
                {"from": "human", "value": "你好"},
                {"from": "gpt", "value": "你好，我可以帮你什么？"},
            ],
            "system": "你是助手",
        }
    ]

    dataset = service.save_uploaded_dataset(
        "chat.json",
        json.dumps(payload).encode("utf-8"),
        formatting="sharegpt",
    )

    dataset_info = json.loads((workspace.datasets_dir / "dataset_info.json").read_text(encoding="utf-8"))
    assert dataset_info[dataset.id]["formatting"] == "sharegpt"
    assert dataset_info[dataset.id]["columns"] == {
        "messages": "conversations",
        "system": "system",
        "tools": "tools",
    }
    assert dataset_info[dataset.id]["tags"]["user_tag"] == "human"
    assert dataset_info[dataset.id]["tags"]["assistant_tag"] == "gpt"


def test_upload_sharegpt_dataset_rejects_invalid_roles(tmp_path):
    service = DatasetService(Workspace(tmp_path), builtin_data_dir=tmp_path / "missing-data")

    with pytest.raises(InvalidDatasetError, match="human and gpt"):
        service.save_uploaded_dataset(
            "chat.json",
            b'[{"conversations": [{"from": "human", "value": "hello"}]}]',
            formatting="sharegpt",
        )


def test_list_datasets_includes_local_builtin_and_uploaded(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "dataset_info.json").write_text(
        json.dumps(
            {
                "identity": {"file_name": "identity.json"},
                "alpaca_en_demo": {"file_name": "alpaca_en_demo.json"},
                "remote_only": {"hf_hub_url": "org/repo"},
            }
        ),
        encoding="utf-8",
    )
    (data_dir / "identity.json").write_text("[]", encoding="utf-8")
    (data_dir / "alpaca_en_demo.json").write_text("[]", encoding="utf-8")
    service = DatasetService(Workspace(tmp_path / "workspace"), builtin_data_dir=data_dir)
    uploaded = service.save_uploaded_dataset("demo.json", b'[{"instruction": "Question", "output": "Answer"}]')

    datasets = service.list_datasets()
    dataset_ids = [dataset.id for dataset in datasets]

    assert dataset_ids == ["identity", "alpaca_en_demo", uploaded.id]
    assert datasets[0].source == "builtin"
    assert datasets[-1].source == "uploaded"
