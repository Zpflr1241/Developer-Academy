"""경로와 실행 설정. 환경 변수로 덮어쓸 수 있다.

DEVACADEMY_CONTENT_DIR  교육 콘텐츠 루트 (기본: <저장소>/content)
DEVACADEMY_DATA_DIR     학습자 데이터 루트 (기본: <저장소>/data)
DEVACADEMY_RUNNER       실행 방식: docker(기본) | local-unsafe
"""
from __future__ import annotations

import os
from pathlib import Path

# platform/server/devacademy/config.py → 저장소 루트는 세 단계 위
REPO_ROOT = Path(__file__).resolve().parents[3]


def content_dir() -> Path:
    return Path(os.environ.get("DEVACADEMY_CONTENT_DIR", REPO_ROOT / "content")).resolve()


def data_dir() -> Path:
    return Path(os.environ.get("DEVACADEMY_DATA_DIR", REPO_ROOT / "data")).resolve()


def runner_mode() -> str:
    mode = os.environ.get("DEVACADEMY_RUNNER", "docker").strip().lower()
    if mode not in ("docker", "local-unsafe"):
        raise ValueError(f"DEVACADEMY_RUNNER는 docker 또는 local-unsafe여야 한다: {mode!r}")
    return mode


RUNNER_DIR = REPO_ROOT / "platform" / "runner"
JUNIT_JAR_LOCAL = RUNNER_DIR / "lib" / "junit-platform-console-standalone.jar"
JUNIT_JAR_CONTAINER = "/opt/runner/lib/junit-platform-console-standalone.jar"

IMAGES = {
    "java": os.environ.get("DEVACADEMY_IMAGE_JAVA", "devacademy-runner-java:17"),
    "rust": os.environ.get("DEVACADEMY_IMAGE_RUST", "devacademy-runner-rust:1.96"),
}
