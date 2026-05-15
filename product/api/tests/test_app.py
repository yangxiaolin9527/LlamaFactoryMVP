from product.api.main import create_app
from product.api.storage import Workspace


def test_create_app_registers_expected_routes(tmp_path):
    app = create_app(workspace=Workspace(tmp_path), start_job_runner=False)
    paths = {route.path for route in app.routes}

    assert "/" in paths
    assert "/api/v1/health" in paths
    assert "/api/v1/datasets" in paths
    assert "/api/v1/models" in paths
    assert "/api/v1/training/jobs" in paths
    assert "/api/v1/training/jobs/{task_id}" in paths
    assert "/api/v1/training/jobs/{task_id}/metrics" in paths
    assert "/api/v1/models/local" in paths
    assert "/api/v1/models/upload" in paths
    assert "/api/v1/training/jobs/{task_id}/artifacts/{artifact_name}" in paths


def test_openapi_contains_training_request_schema(tmp_path):
    app = create_app(workspace=Workspace(tmp_path), start_job_runner=False)
    schema = app.openapi()

    assert schema["info"]["title"] == "LLaMAFactory Product MVP"
    assert "TrainingRequest" in schema["components"]["schemas"]
    assert "/api/v1/training/jobs" in schema["paths"]
