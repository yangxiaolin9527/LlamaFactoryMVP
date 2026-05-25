from __future__ import annotations

from pathlib import Path
from typing import Literal

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .datasets import DatasetService, InvalidDatasetError
from .jobs import JobManager, JobNotFoundError
from .models import InvalidModelError, ModelService
from .schemas import (
    ApiResponse,
    ArtifactInfo,
    CapabilityResponse,
    ConfigSaveRequest,
    EvaluationJobRequest,
    ExportJobRequest,
    LocalDatasetRequest,
    LocalModelRequest,
    PreviewResponse,
    TrainingJobRequest,
    TrainingRequest,
)
from .storage import UnsafeArtifactError, Workspace


def ok(data=None) -> ApiResponse:
    return ApiResponse(success=True, data=data)


def error(code: str, message: str) -> ApiResponse:
    return ApiResponse(success=False, error={"code": code, "message": message})


def create_router(
    workspace: Workspace,
    dataset_service: DatasetService,
    model_service: ModelService,
    job_manager: JobManager,
) -> APIRouter:
    router = APIRouter(prefix="/api/v1")

    @router.get("/health", response_model=ApiResponse)
    async def health():
        return ok({"status": "ok"})

    @router.get("/capabilities", response_model=ApiResponse)
    async def capabilities():
        return ok(
            CapabilityResponse(
                training_stages=["sft", "rm", "ppo", "dpo", "kto", "pt"],
                finetuning_types=["full", "freeze", "lora", "oft"],
                templates=["qwen3_nothink", "qwen", "llama3", "default"],
                quantization_bits=["none", "8", "4", "6", "5", "3", "2", "1"],
                quantization_methods=["bnb", "hqq", "eetq"],
                boosters=["auto", "flashattn2", "unsloth", "liger_kernel"],
                infer_backends=["huggingface", "vllm", "sglang"],
                export_quantization_bits=["none", "8", "4", "3", "2"],
            ).model_dump()
        )

    @router.get("/datasets", response_model=ApiResponse)
    async def list_datasets():
        return ok([dataset.model_dump() for dataset in dataset_service.list_datasets()])

    @router.post("/datasets", response_model=ApiResponse)
    async def upload_dataset(
        file: UploadFile = File(...),
        formatting: Literal["alpaca", "sharegpt"] = Form("alpaca"),
    ):
        try:
            content = await file.read()
            dataset = dataset_service.save_uploaded_dataset(
                file.filename or "dataset.json", content, formatting=formatting
            )
        except InvalidDatasetError as exc:
            raise HTTPException(status_code=400, detail=error("invalid_dataset", str(exc)).model_dump())
        return ok(dataset.model_dump())

    @router.post("/datasets/local", response_model=ApiResponse)
    async def register_local_dataset(request: LocalDatasetRequest):
        try:
            dataset = dataset_service.register_local_dataset(
                request.path, formatting=request.formatting, name=request.name
            )
        except InvalidDatasetError as exc:
            raise HTTPException(status_code=400, detail=error("invalid_dataset", str(exc)).model_dump())
        return ok(dataset.model_dump())

    @router.get("/models", response_model=ApiResponse)
    async def list_models():
        return ok([model.model_dump() for model in model_service.list_models()])

    @router.post("/models/local", response_model=ApiResponse)
    async def register_local_model(request: LocalModelRequest):
        try:
            model = model_service.register_local_model(request.path, template=request.template, name=request.name)
        except InvalidModelError as exc:
            raise HTTPException(status_code=400, detail=error("invalid_model", str(exc)).model_dump())
        return ok(model.model_dump())

    @router.post("/models/upload", response_model=ApiResponse)
    async def upload_model(file: UploadFile = File(...), template: str = Form("qwen3_nothink")):
        try:
            content = await file.read()
            model = model_service.save_uploaded_model(file.filename or "model.zip", content, template=template)
        except InvalidModelError as exc:
            raise HTTPException(status_code=400, detail=error("invalid_model", str(exc)).model_dump())
        return ok(model.model_dump())

    @router.post("/training/preview", response_model=PreviewResponse)
    async def preview_training(request: TrainingJobRequest):
        payload = job_manager.preview_training(request, uploaded_dataset=dataset_service.is_uploaded_dataset(request.dataset))
        return payload

    @router.post("/training/jobs", response_model=ApiResponse)
    async def create_training_job(request: TrainingRequest):
        request = request.model_copy(
            update={"model_name_or_path": model_service.resolve_model_path(request.model_name_or_path)}
        )
        uploaded_dataset = dataset_service.is_uploaded_dataset(request.dataset)
        status = job_manager.create_job(request, uploaded_dataset=uploaded_dataset)
        return ok(status.model_dump(mode="json"))

    @router.post("/evaluation/preview", response_model=PreviewResponse)
    async def preview_eval(request: EvaluationJobRequest):
        payload = job_manager.preview_eval(request, uploaded_dataset=dataset_service.is_uploaded_dataset(request.dataset))
        return payload

    @router.post("/evaluation/jobs", response_model=ApiResponse)
    async def create_eval_job(request: EvaluationJobRequest):
        request = request.model_copy(
            update={"model_name_or_path": model_service.resolve_model_path(request.model_name_or_path)}
        )
        status = job_manager.create_eval_job(request, uploaded_dataset=dataset_service.is_uploaded_dataset(request.dataset))
        return ok(status.model_dump(mode="json"))

    @router.post("/exports/preview", response_model=PreviewResponse)
    async def preview_export(request: ExportJobRequest):
        request = request.model_copy(update={"model_name_or_path": model_service.resolve_model_path(request.model_name_or_path)})
        payload = job_manager.preview_export(request)
        return payload

    @router.post("/exports/jobs", response_model=ApiResponse)
    async def create_export_job(request: ExportJobRequest):
        request = request.model_copy(update={"model_name_or_path": model_service.resolve_model_path(request.model_name_or_path)})
        status = job_manager.create_export_job(request)
        return ok(status.model_dump(mode="json"))

    @router.get("/training/jobs", response_model=ApiResponse)
    async def list_training_jobs():
        return ok([job.model_dump(mode="json") for job in job_manager.list_jobs()])

    @router.get("/training/jobs/{task_id}", response_model=ApiResponse)
    async def get_training_job(task_id: str):
        try:
            return ok(job_manager.get_job(task_id).model_dump(mode="json"))
        except JobNotFoundError:
            raise HTTPException(status_code=404, detail=error("job_not_found", "Job not found.").model_dump())

    @router.post("/training/jobs/{task_id}/cancel", response_model=ApiResponse)
    async def cancel_training_job(task_id: str):
        try:
            status = await job_manager.cancel_job(task_id)
        except JobNotFoundError:
            raise HTTPException(status_code=404, detail=error("job_not_found", "Job not found.").model_dump())
        return ok(status.model_dump(mode="json"))

    @router.delete("/training/jobs/{task_id}", response_model=ApiResponse)
    async def delete_training_job(task_id: str):
        try:
            job_manager.delete_job(task_id)
        except JobNotFoundError:
            raise HTTPException(status_code=404, detail=error("job_not_found", "Job not found.").model_dump())
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=error("job_not_finished", str(exc)).model_dump())
        return ok({"task_id": task_id})

    @router.get("/training/jobs/{task_id}/metrics", response_model=ApiResponse)
    async def get_training_metrics(task_id: str):
        try:
            metrics = job_manager.read_metrics(task_id)
        except JobNotFoundError:
            raise HTTPException(status_code=404, detail=error("job_not_found", "Job not found.").model_dump())
        return ok(metrics.model_dump())

    @router.get("/training/jobs/{task_id}/logs", response_model=ApiResponse)
    async def get_training_logs(task_id: str, tail: int = 20000):
        try:
            logs = job_manager.read_logs(task_id, tail=max(1, min(tail, 100000)))
        except JobNotFoundError:
            raise HTTPException(status_code=404, detail=error("job_not_found", "Job not found.").model_dump())
        return ok(logs.model_dump())

    @router.get("/training/jobs/{task_id}/artifacts", response_model=ApiResponse)
    async def list_training_artifacts(task_id: str):
        names = [
            "train.yaml",
            "eval.yaml",
            "export_config.json",
            "stdout.log",
            "stderr.log",
            "running_log.txt",
            "trainer_log.jsonl",
            "output.zip",
        ]
        artifacts: list[ArtifactInfo] = []
        for name in names:
            try:
                artifact = workspace.resolve_artifact(task_id, name)
            except UnsafeArtifactError:
                continue
            artifacts.append(
                ArtifactInfo(
                    name=name,
                    size=artifact.path.stat().st_size,
                    media_type=artifact.media_type,
                )
            )
        return ok([artifact.model_dump() for artifact in artifacts])

    @router.get("/training/jobs/{task_id}/artifacts/{artifact_name}")
    async def download_training_artifact(task_id: str, artifact_name: str):
        try:
            artifact = workspace.resolve_artifact(task_id, artifact_name)
        except UnsafeArtifactError:
            raise HTTPException(status_code=404, detail="Artifact not found.")
        return FileResponse(path=artifact.path, filename=artifact.filename, media_type=artifact.media_type)

    @router.get("/configs", response_model=ApiResponse)
    async def list_configs():
        return ok([item.model_dump() for item in job_manager.list_configs()])

    @router.post("/configs", response_model=ApiResponse)
    async def save_config(request: ConfigSaveRequest):
        return ok(job_manager.save_config(request).model_dump())

    @router.get("/configs/{name}", response_model=ApiResponse)
    async def get_config(name: str):
        try:
            payload = job_manager.load_config(name)
        except JobNotFoundError:
            raise HTTPException(status_code=404, detail=error("config_not_found", "Config not found.").model_dump())
        return ok({"name": name, **payload})

    return router


def web_dir() -> Path:
    vue_dist = Path(__file__).resolve().parents[1] / "web-vue" / "dist"
    if vue_dist.is_dir():
        return vue_dist
    return Path(__file__).resolve().parents[1] / "web"
