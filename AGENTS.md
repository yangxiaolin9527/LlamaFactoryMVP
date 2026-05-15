# Repository Guidelines

## Project Structure & Module Organization

This repository uses a Python `src/` layout. Core LLaMA-Factory code lives in `src/llamafactory/`, with CLI entry points in `src/train.py`, `src/webui.py`, and `src/api.py`. Tests for the upstream package are split between `tests/` and `tests_v1/`. Product MVP code is isolated under `product/`: `product/api/` contains the FastAPI backend, `product/api/tests/` its focused tests, `product/web/` the static UI, and `product/docs/` implementation notes. Training examples live in `examples/`, sample datasets in `data/`, docs in `docs/`, scripts in `scripts/`, and Docker assets in `docker/`.

## Build, Test, and Development Commands

- `make build`: build the Python package using `uv build` when available, otherwise `python -m build`.
- `make quality`: run Ruff lint checks and formatting checks over `scripts`, `src`, `tests`, and `tests_v1`.
- `make style`: auto-fix Ruff lint issues and format the same directories.
- `make test`: run the main pytest suite with `WANDB_DISABLED=true`.
- `.venv/bin/pytest product/api/tests -q`: run the product MVP API tests.
- `.venv/bin/uvicorn product.api.main:app --host 127.0.0.1 --port 8000`: start the product API and static UI locally.

## Coding Style & Naming Conventions

Use Python 3.11+ syntax and 4-space indentation. Ruff is the source of truth: line length is 119, imports are sorted with `llamafactory` as first-party, and formatting uses double quotes. Use `snake_case` for modules, functions, variables, and test files; use `PascalCase` for classes and Pydantic models. Keep product MVP changes inside `product/` unless they intentionally modify core package behavior.

## Testing Guidelines

Use pytest. Name test files `test_*.py` and keep product API tests under `product/api/tests/`. Prefer focused tests for API contracts, YAML generation, storage safety, and job state changes. Run the smallest relevant test path first, then `make test` when touching shared `src/llamafactory/` behavior.

## Commit & Pull Request Guidelines

Recent history uses concise subjects such as `feat: restful rebuilding initial`, `fix(data/converter): ...`, and `[assets] ...`. Prefer `type(scope): summary` for code changes; bracketed scopes are acceptable for assets or docs. Pull requests should explain the change, list verification commands, link related issues, and include screenshots for UI changes in `product/web/` or WebUI surfaces.

## Security & Configuration Tips

Do not commit runtime data, model artifacts, credentials, or local environment files. `product/workspace/` is ignored and should remain the storage root for uploaded datasets, job logs, and artifacts. When answering library, framework, SDK, API, CLI, or cloud-service questions, use `ctx7` to fetch current documentation before responding.
