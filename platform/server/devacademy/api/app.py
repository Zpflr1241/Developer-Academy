"""FastAPI 애플리케이션 팩토리."""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .. import __version__
from .routes import backup, content, exercises, learning, runs
from .state import AppState, default_dirs

CORS_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]


def create_app(content_dir: Path | str | None = None, data_dir: Path | str | None = None) -> FastAPI:
    """content_dir·data_dir를 생략하면 config(환경 변수 DEVACADEMY_CONTENT_DIR, DEVACADEMY_DATA_DIR)를 따른다."""
    cdir, ddir = default_dirs(content_dir, data_dir)
    app = FastAPI(title="Developer Academy API", version=__version__)
    app.state.devacademy = AppState(cdir, ddir)
    app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=False,
                       allow_methods=["*"], allow_headers=["*"])
    for module in (content, exercises, runs, learning, backup):
        app.include_router(module.router)
    return app
