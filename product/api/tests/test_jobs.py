import asyncio
import json
import sys

import pytest

from product.api.jobs import JobManager
from product.api.schemas import EvaluationJobRequest, ExportJobRequest, JobStatus, JobType, TrainingRequest
from product.api.storage import Workspace


def test_parse_trainer_log_uses_last_json_line(tmp_path):
    manager = JobManager(Workspace(tmp_path), command_factory=lambda _: [sys.executable, "-c", ""])
    output_dir = manager.workspace.job_output_dir("job_1")
    output_dir.mkdir(parents=True)
    (output_dir / "trainer_log.jsonl").write_text(
        "\n".join(
            [
                json.dumps({"current_steps": 1, "total_steps": 3, "loss": 2.0, "epoch": 0.1, "percentage": 33.33}),
                json.dumps({"current_steps": 2, "total_steps": 3, "loss": 1.5, "epoch": 0.2, "percentage": 66.67}),
            ]
        ),
        encoding="utf-8",
    )

    progress = manager.read_progress("job_1")

    assert progress.current_step == 2
    assert progress.total_steps == 3
    assert progress.loss == 1.5
    assert progress.epoch == 0.2
    assert progress.percentage == 66.67


def test_read_metrics_returns_loss_series_from_trainer_log(tmp_path):
    manager = JobManager(Workspace(tmp_path), command_factory=lambda _: [sys.executable, "-c", ""])
    output_dir = manager.workspace.job_output_dir("job_1")
    output_dir.mkdir(parents=True)
    (output_dir / "trainer_log.jsonl").write_text(
        "\n".join(
            [
                json.dumps({"current_steps": 1, "total_steps": 3, "loss": 2.0, "epoch": 0.1, "percentage": 33.33}),
                "not-json",
                json.dumps({"current_steps": 2, "total_steps": 3, "loss": 1.5, "epoch": 0.2, "percentage": 66.67}),
                json.dumps({"current_steps": 3, "total_steps": 3, "eval_loss": 1.1, "percentage": 100.0}),
            ]
        ),
        encoding="utf-8",
    )

    metrics = manager.read_metrics("job_1")

    assert [point.step for point in metrics.points] == [1, 2, 3]
    assert [point.loss for point in metrics.points] == [2.0, 1.5, None]
    assert metrics.points[-1].eval_loss == 1.1


def test_job_manager_runs_fake_training_to_success(tmp_path):
    asyncio.run(_run_fake_training_to_success(tmp_path))


async def _run_fake_training_to_success(tmp_path):
    script = tmp_path / "fake_train.py"
    script.write_text(
        """
import json
import os
import pathlib
import sys

yaml_path = pathlib.Path(sys.argv[1])
job_dir = yaml_path.parent
output_dir = job_dir / "output"
output_dir.mkdir(parents=True, exist_ok=True)
(output_dir / "running_log.txt").write_text("started\\nfinished\\n", encoding="utf-8")
(output_dir / "trainer_log.jsonl").write_text(
    json.dumps({"current_steps": 1, "total_steps": 1, "loss": 0.7, "epoch": 1.0, "percentage": 100.0}) + "\\n",
    encoding="utf-8",
)
(output_dir / "adapter_model.safetensors").write_text("weights", encoding="utf-8")
print("ok")
""".strip(),
        encoding="utf-8",
    )
    workspace = Workspace(tmp_path / "workspace")
    manager = JobManager(
        workspace,
        command_factory=lambda yaml_path: [sys.executable, str(script), str(yaml_path)],
        poll_interval=0.01,
    )

    await manager.start()
    try:
        job = manager.create_job(TrainingRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo"), False)

        for _ in range(200):
            status = manager.get_job(job.task_id)
            if status.status == JobStatus.SUCCEEDED:
                break
            await asyncio.sleep(0.02)
        else:
            pytest.fail("job did not succeed")

        status = manager.get_job(job.task_id)
        assert status.pid is not None
        assert status.current_step == 1
        assert status.total_steps == 1
        assert status.loss == 0.7
        assert status.percentage == 100.0
        assert (workspace.job_dir(job.task_id) / "train.yaml").is_file()
        assert "ok" in (workspace.job_dir(job.task_id) / "stdout.log").read_text(encoding="utf-8")
        assert (workspace.job_output_dir(job.task_id) / "adapter_model.safetensors").is_file()
    finally:
        await manager.stop()


def test_cancel_queued_job_marks_cancelled(tmp_path):
    asyncio.run(_cancel_queued_job_marks_cancelled(tmp_path))


async def _cancel_queued_job_marks_cancelled(tmp_path):
    workspace = Workspace(tmp_path)
    manager = JobManager(workspace, command_factory=lambda _: [sys.executable, "-c", ""], poll_interval=10)

    first = manager.create_job(TrainingRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo"), False)
    second = manager.create_job(TrainingRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo"), False)
    manager._current_task_id = first.task_id

    cancelled = await manager.cancel_job(second.task_id)

    assert cancelled.status == JobStatus.CANCELLED
    assert manager.get_job(second.task_id).status == JobStatus.CANCELLED


def test_delete_finished_job_removes_workspace_files(tmp_path):
    workspace = Workspace(tmp_path)
    manager = JobManager(workspace, command_factory=lambda _: [sys.executable, "-c", ""], poll_interval=10)
    job = manager.create_job(TrainingRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo"), False)
    record = manager._get_record(job.task_id)
    manager._update_record(record, status=JobStatus.SUCCEEDED)

    manager.delete_job(job.task_id)

    with pytest.raises(KeyError):
        manager.get_job(job.task_id)
    assert not workspace.job_dir(job.task_id).exists()


def test_read_metrics_for_unknown_job_returns_empty_series(tmp_path):
    manager = JobManager(Workspace(tmp_path), command_factory=lambda _: [sys.executable, "-c", ""])

    metrics = manager.read_metrics("missing")

    assert metrics.points == []


def test_job_manager_creates_eval_and_export_job_records(tmp_path):
    workspace = Workspace(tmp_path)
    manager = JobManager(workspace, command_factory=lambda _: [sys.executable, "-c", ""], poll_interval=10)

    eval_job = manager.create_eval_job(
        EvaluationJobRequest(model_name_or_path="/models/qwen", dataset="alpaca_en_demo"),
        uploaded_dataset=False,
    )
    export_job = manager.create_export_job(
        ExportJobRequest(
            model_name_or_path="/models/qwen",
            adapter_name_or_path=["/adapters/job1"],
            export_dir=str(tmp_path / "exported"),
        )
    )

    assert eval_job.job_type == JobType.EVAL
    assert export_job.job_type == JobType.EXPORT
    assert (workspace.job_dir(eval_job.task_id) / "eval.yaml").is_file()
    assert (workspace.job_dir(export_job.task_id) / "export_config.json").is_file()
