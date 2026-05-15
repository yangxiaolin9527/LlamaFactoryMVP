from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .datasets import DatasetService
from .jobs import CommandFactory, JobManager
from .models import ModelService
from .routes import create_router, web_dir
from .storage import Workspace


def create_app(
    workspace: Workspace | None = None,
    builtin_data_dir: Path | str = "data",
    command_factory: CommandFactory | None = None,
    start_job_runner: bool = True,
) -> FastAPI:
    workspace = workspace or Workspace()
    dataset_service = DatasetService(workspace, builtin_data_dir=builtin_data_dir)
    model_service = ModelService(workspace)
    job_manager = JobManager(workspace, command_factory=command_factory) if command_factory else JobManager(workspace)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if start_job_runner:
            await job_manager.start()
        yield
        if start_job_runner:
            await job_manager.stop()

    app = FastAPI(title="LLaMAFactory Product MVP", version="0.1.0", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(create_router(workspace, dataset_service, model_service, job_manager))

    static_dir = web_dir()

    
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", include_in_schema=False)
    async def index():
        return FileResponse(static_dir / "index.html")

    from fastapi.openapi.docs import get_swagger_ui_html
    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui_html():
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=app.title + " - 离线版 Swagger UI",
            oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
            # 指向本地的静态文件
            swagger_js_url="/static/swagger-ui-bundle.js",
            swagger_css_url="/static/swagger-ui.css",
        )
    
    return app


app = create_app()


def main() -> None:
    import uvicorn

    uvicorn.run("product.api.main:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    asyncio.run(asyncio.to_thread(main))
