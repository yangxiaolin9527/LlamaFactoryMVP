from __future__ import annotations

import asyncio
import json
import os
import shutil
import signal
import sys
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from .schemas import (
    ConfigInfo,
    ConfigSaveRequest,
    EvaluationJobRequest,
    ExportJobRequest,
    JobRecord,
    JobStatus,
    JobType,
    LogsResponse,
    MetricPoint,
    MetricsResponse,
    ProgressInfo,
    PreviewResponse,
    TaskStatus,
    TrainingRequest,
)
from .storage import Workspace
from .yaml_builder import build_eval_yaml, build_export_args, build_export_config_json, build_training_yaml, format_preview_command


CommandFactory = Callable[[Path], list[str]]


def default_command_factory(yaml_path: Path) -> list[str]:
    command = os.getenv("PRODUCT_TRAINING_COMMAND")
    if command:
        return [part.format(yaml=str(yaml_path)) for part in command.split()]
    return ["llamafactory-cli", "train", str(yaml_path)]


class JobNotFoundError(KeyError):
    pass


class JobManager:
    def __init__(
        self,
        workspace: Workspace,
        command_factory: CommandFactory = default_command_factory,
        poll_interval: float = 1.0,
    ) -> None:
        self.workspace = workspace
        self.command_factory = command_factory
        self.poll_interval = poll_interval
        self._jobs: dict[str, JobRecord] = {}
        self._processes: dict[str, asyncio.subprocess.Process] = {}
        self._runner_task: asyncio.Task | None = None
        self._stop_requested = False
        self._current_task_id: str | None = None
        self._load_jobs()

    async def start(self) -> None:
        if self._runner_task is None or self._runner_task.done():
            self._stop_requested = False
            self._runner_task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        self._stop_requested = True
        if self._runner_task is not None:
            self._runner_task.cancel()
            try:
                await self._runner_task
            except asyncio.CancelledError:
                pass
        for task_id in list(self._processes):
            await self.cancel_job(task_id)

    def create_job(self, request: TrainingRequest, uploaded_dataset: bool) -> TaskStatus:
        return self._create_training_job(request, uploaded_dataset)

    def create_eval_job(self, request: EvaluationJobRequest, uploaded_dataset: bool) -> TaskStatus:
        return self._create_eval_job(request, uploaded_dataset)

    def create_export_job(self, request: ExportJobRequest) -> TaskStatus:
        return self._create_export_job(request)

    def preview_training(self, request: TrainingRequest, uploaded_dataset: bool) -> PreviewResponse:
        task_id = self._preview_task_id()
        yaml_text = build_training_yaml(request, self.workspace, task_id, uploaded_dataset=uploaded_dataset)
        return PreviewResponse(
            job_type=JobType.TRAIN,
            yaml=yaml_text,
            command=format_preview_command("train", yaml_text),
        )

    def preview_eval(self, request: EvaluationJobRequest, uploaded_dataset: bool) -> PreviewResponse:
        task_id = self._preview_task_id()
        yaml_text = build_eval_yaml(request, self.workspace, task_id, uploaded_dataset=uploaded_dataset)
        return PreviewResponse(
            job_type=JobType.EVAL,
            yaml=yaml_text,
            command=format_preview_command("train", yaml_text),
        )

    def preview_export(self, request: ExportJobRequest) -> PreviewResponse:
        args = build_export_args(request)
        return PreviewResponse(job_type=JobType.EXPORT, args=args, command="llamafactory-cli export <export_config.json>")

    def save_config(self, request: ConfigSaveRequest) -> ConfigInfo:
        path = self.workspace.root / "configs"
        path.mkdir(parents=True, exist_ok=True)
        config_path = path / f"{request.name}.json"
        self.workspace.write_json(config_path, {"kind": request.kind, "payload": request.payload})
        return ConfigInfo(name=request.name, kind=request.kind)

    def list_configs(self) -> list[ConfigInfo]:
        config_dir = self.workspace.root / "configs"
        if not config_dir.is_dir():
            return []
        items: list[ConfigInfo] = []
        for path in sorted(config_dir.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            items.append(ConfigInfo(name=path.stem, kind=raw.get("kind", "training")))
        return items

    def load_config(self, name: str) -> dict[str, object]:
        config_path = self.workspace.root / "configs" / f"{name}.json"
        if not config_path.is_file():
            raise JobNotFoundError(name)
        return json.loads(config_path.read_text(encoding="utf-8"))

    def _create_training_job(self, request: TrainingRequest, uploaded_dataset: bool) -> TaskStatus:
        now = self._now()
        task_id = f"job_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        job_dir = self.workspace.job_dir(task_id)
        job_dir.mkdir(parents=True, exist_ok=True)
        self.workspace.job_output_dir(task_id).mkdir(parents=True, exist_ok=True)
        yaml_text = build_training_yaml(request, self.workspace, task_id, uploaded_dataset=uploaded_dataset)
        self.workspace.job_yaml_path(task_id).write_text(yaml_text, encoding="utf-8")
        self.workspace.write_json(self.workspace.job_request_path(task_id), request.model_dump())

        record = JobRecord(
            task_id=task_id,
            name=request.name,
            job_type=JobType.TRAIN,
            status=JobStatus.QUEUED,
            request=request,
            yaml_path=str(self.workspace.job_yaml_path(task_id)),
            output_dir=str(self.workspace.job_output_dir(task_id)),
            created_at=now,
            updated_at=now,
        )
        self._jobs[task_id] = record
        self._save_job(record)
        return self._status_from_record(record)

    def _create_eval_job(self, request: EvaluationJobRequest, uploaded_dataset: bool) -> TaskStatus:
        now = self._now()
        task_id = f"job_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        job_dir = self.workspace.job_dir(task_id)
        job_dir.mkdir(parents=True, exist_ok=True)
        self.workspace.job_output_dir(task_id).mkdir(parents=True, exist_ok=True)
        yaml_text = build_eval_yaml(request, self.workspace, task_id, uploaded_dataset=uploaded_dataset)
        self.workspace.job_eval_yaml_path(task_id).write_text(yaml_text, encoding="utf-8")
        self.workspace.write_json(self.workspace.job_request_path(task_id), request.model_dump())

        record = JobRecord(
            task_id=task_id,
            job_type=JobType.EVAL,
            status=JobStatus.QUEUED,
            request=request,
            yaml_path=str(self.workspace.job_eval_yaml_path(task_id)),
            output_dir=str(self.workspace.job_output_dir(task_id)),
            created_at=now,
            updated_at=now,
        )
        self._jobs[task_id] = record
        self._save_job(record)
        return self._status_from_record(record)

    def _create_export_job(self, request: ExportJobRequest) -> TaskStatus:
        now = self._now()
        task_id = f"job_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        job_dir = self.workspace.job_dir(task_id)
        job_dir.mkdir(parents=True, exist_ok=True)
        self.workspace.job_output_dir(task_id).mkdir(parents=True, exist_ok=True)
        export_json = build_export_config_json(request)
        self.workspace.job_export_config_path(task_id).write_text(export_json, encoding="utf-8")
        self.workspace.write_json(self.workspace.job_request_path(task_id), request.model_dump())

        record = JobRecord(
            task_id=task_id,
            job_type=JobType.EXPORT,
            status=JobStatus.QUEUED,
            request=request,
            yaml_path=str(self.workspace.job_export_config_path(task_id)),
            output_dir=str(self.workspace.job_output_dir(task_id)),
            created_at=now,
            updated_at=now,
        )
        self._jobs[task_id] = record
        self._save_job(record)
        return self._status_from_record(record)

    def list_jobs(self) -> list[TaskStatus]:
        return [self.get_job(task_id) for task_id in sorted(self._jobs.keys(), reverse=True)]

    def get_job(self, task_id: str) -> TaskStatus:
        record = self._get_record(task_id)
        progress = self.read_progress(task_id)
        updated = record.model_copy(
            update={
                "current_step": progress.current_step,
                "total_steps": progress.total_steps,
                "percentage": progress.percentage,
                "epoch": progress.epoch,
                "loss": progress.loss,
            }
        )
        self._jobs[task_id] = updated
        return self._status_from_record(updated)

    async def cancel_job(self, task_id: str) -> TaskStatus:
        record = self._get_record(task_id)
        if record.status == JobStatus.QUEUED:
            record = self._update_record(record, status=JobStatus.CANCELLED, message="Cancelled before start.")
            return self._status_from_record(record)

        process = self._processes.get(task_id)
        if record.status == JobStatus.RUNNING and process is not None:
            if process.returncode is None:
                try:
                    process.send_signal(signal.SIGABRT)
                    await asyncio.wait_for(process.wait(), timeout=3)
                except Exception:
                    process.terminate()
                    await process.wait()
            record = self._update_record(record, status=JobStatus.CANCELLED, message="Cancelled by user.")
            return self._status_from_record(record)

        return self._status_from_record(record)

    def delete_job(self, task_id: str) -> None:
        record = self._get_record(task_id)
        if record.status in {JobStatus.QUEUED, JobStatus.RUNNING}:
            raise ValueError("Only finished jobs can be deleted.")
        self._jobs.pop(task_id, None)
        shutil.rmtree(self.workspace.job_dir(task_id), ignore_errors=True)

    def read_logs(self, task_id: str, tail: int = 20000) -> LogsResponse:
        record = self._get_record(task_id)
        job_dir = self.workspace.job_dir(record.task_id)
        output_dir = self.workspace.job_output_dir(record.task_id)
        return LogsResponse(
            stdout=self.workspace.read_tail(job_dir / "stdout.log", max_chars=tail),
            stderr=self.workspace.read_tail(job_dir / "stderr.log", max_chars=tail),
            running_log=self.workspace.read_tail(output_dir / "running_log.txt", max_chars=tail),
        )

    def read_metrics(self, task_id: str) -> MetricsResponse:
        trainer_log_path = self.workspace.job_output_dir(task_id) / "trainer_log.jsonl"
        if not trainer_log_path.is_file():
            return MetricsResponse(points=[])

        points: list[MetricPoint] = []
        for line in trainer_log_path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError:
                continue
            points.append(
                MetricPoint(
                    step=raw.get("current_steps"),
                    total_steps=raw.get("total_steps"),
                    percentage=raw.get("percentage"),
                    epoch=raw.get("epoch"),
                    loss=raw.get("loss"),
                    eval_loss=raw.get("eval_loss"),
                    learning_rate=raw.get("lr"),
                    elapsed_time=raw.get("elapsed_time"),
                    remaining_time=raw.get("remaining_time"),
                )
            )
        return MetricsResponse(points=points)

    def read_progress(self, task_id: str) -> ProgressInfo:
        output_dir = self.workspace.job_output_dir(task_id)
        trainer_log_path = output_dir / "trainer_log.jsonl"
        if trainer_log_path.is_file():
            latest: dict | None = None
            for line in trainer_log_path.read_text(encoding="utf-8", errors="replace").splitlines():
                if not line.strip():
                    continue
                try:
                    latest = json.loads(line)
                except json.JSONDecodeError:
                    continue
            if latest:
                return ProgressInfo(
                    current_step=latest.get("current_steps"),
                    total_steps=latest.get("total_steps"),
                    percentage=latest.get("percentage"),
                    epoch=latest.get("epoch"),
                    loss=latest.get("loss"),
                )

        trainer_state_path = output_dir / "trainer_state.json"
        if trainer_state_path.is_file():
            try:
                state = json.loads(trainer_state_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return ProgressInfo()
            latest_log = state.get("log_history", [{}])[-1] if state.get("log_history") else {}
            return ProgressInfo(
                current_step=state.get("global_step"),
                total_steps=state.get("max_steps"),
                epoch=latest_log.get("epoch"),
                loss=latest_log.get("loss"),
            )

        return ProgressInfo()

    async def _run_loop(self) -> None:
        while not self._stop_requested:
            if self._current_task_id is None:
                next_record = self._next_queued_job()
                if next_record is not None:
                    self._current_task_id = next_record.task_id
                    await self._run_job(next_record)
                    self._current_task_id = None
                    continue
            await asyncio.sleep(self.poll_interval)

    async def _run_job(self, record: JobRecord) -> None:
        job_dir = self.workspace.job_dir(record.task_id)
        stdout_path = job_dir / "stdout.log"
        stderr_path = job_dir / "stderr.log"
        env = os.environ.copy()
        env["LLAMABOARD_ENABLED"] = "1"
        env["LLAMABOARD_WORKDIR"] = str(self.workspace.job_output_dir(record.task_id))

        record = self._update_record(record, status=JobStatus.RUNNING, message="Training process started.")
        if record.job_type == JobType.EXPORT:
            command = self._export_command_factory(Path(record.yaml_path))
        else:
            command = self.command_factory(Path(record.yaml_path))
        with stdout_path.open("w", encoding="utf-8") as stdout, stderr_path.open("w", encoding="utf-8") as stderr:
            process = await asyncio.create_subprocess_exec(*command, stdout=stdout, stderr=stderr, env=env)
            self._processes[record.task_id] = process
            record = self._update_record(record, pid=process.pid)
            return_code = await process.wait()

        self._processes.pop(record.task_id, None)
        current = self._get_record(record.task_id)
        if current.status == JobStatus.CANCELLED:
            return
        if return_code == 0:
            self._update_record(
                current, status=JobStatus.SUCCEEDED, return_code=return_code, message="Training succeeded."
            )
        else:
            self._update_record(
                current,
                status=JobStatus.FAILED,
                return_code=return_code,
                message=f"Training failed with return code {return_code}.",
            )

    def _export_command_factory(self, config_path: Path) -> list[str]:
        command = os.getenv("PRODUCT_EXPORT_COMMAND")
        if command:
            return [part.format(config=str(config_path)) for part in command.split()]
        return ["llamafactory-cli", "export", str(config_path)]

    def _next_queued_job(self) -> JobRecord | None:
        queued = [job for job in self._jobs.values() if job.status == JobStatus.QUEUED]
        if not queued:
            return None
        return sorted(queued, key=lambda job: job.created_at)[0]

    def _load_jobs(self) -> None:
        for status_path in self.workspace.jobs_dir.glob("*/status.json"):
            try:
                record = JobRecord.model_validate_json(status_path.read_text(encoding="utf-8"))
            except Exception:
                continue
            if record.status == JobStatus.RUNNING:
                record = record.model_copy(
                    update={
                        "status": JobStatus.FAILED,
                        "message": "API restarted or process missing.",
                        "updated_at": self._now(),
                    }
                )
                self.workspace.write_json(status_path, record.model_dump(mode="json"))
            self._jobs[record.task_id] = record

    def _get_record(self, task_id: str) -> JobRecord:
        try:
            return self._jobs[task_id]
        except KeyError as err:
            raise JobNotFoundError(task_id) from err

    def _update_record(self, record: JobRecord, **changes) -> JobRecord:
        updated = record.model_copy(update={**changes, "updated_at": self._now()})
        self._jobs[updated.task_id] = updated
        self._save_job(updated)
        return updated

    def _save_job(self, record: JobRecord) -> None:
        self.workspace.write_json(self.workspace.job_status_path(record.task_id), record.model_dump(mode="json"))

    def _status_from_record(self, record: JobRecord) -> TaskStatus:
        progress = self.read_progress(record.task_id)
        return TaskStatus(
            task_id=record.task_id,
            name=record.name,
            job_type=record.job_type,
            status=record.status,
            model_name_or_path=getattr(record.request, "model_name_or_path", None),
            dataset=getattr(record.request, "dataset", None),
            pid=record.pid,
            current_step=progress.current_step if progress.current_step is not None else record.current_step,
            total_steps=progress.total_steps if progress.total_steps is not None else record.total_steps,
            percentage=progress.percentage if progress.percentage is not None else record.percentage,
            epoch=progress.epoch if progress.epoch is not None else record.epoch,
            loss=progress.loss if progress.loss is not None else record.loss,
            message=record.message,
        )

    def _now(self) -> str:
        return datetime.now(UTC).isoformat()

    def _preview_task_id(self) -> str:
        return f"preview_{uuid.uuid4().hex[:8]}"


if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
