"""애플리케이션 상태: 콘텐츠 색인, 학습자 저장소, 실행 환경 관문."""
from __future__ import annotations

import shutil
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from .. import __version__, config
from ..content.repository import ContentRepository
from ..runner.sandbox import runner_health
from ..store import Store
from .errors import runner_unavailable
from .search import SearchIndex

MAX_SANDBOX_JOBS = 2


class ContentState:
    """한 시점의 콘텐츠 색인. 다시 읽을 때는 새 객체를 만들어 통째로 바꾼다."""

    def __init__(self, root: Path):
        try:
            self.repo = ContentRepository(root)
        except Exception as e:  # 콘텐츠가 깨져도 서버는 떠야 한다
            self.repo = ContentRepository(Path(root) / "__unreadable__")
            self.repo.load_errors.insert(0, f"콘텐츠를 읽지 못했다: {type(e).__name__}: {e}")
        try:
            self.search = SearchIndex(self.repo)
        except Exception as e:
            self.repo.load_errors.append(f"검색 색인을 만들지 못했다: {type(e).__name__}: {e}")
            self.search = SearchIndex(ContentRepository(Path(root) / "__unreadable__"))


class RunnerGate:
    """샌드박스 작업의 동시 실행 수 제한과 실행 환경 사용 가능 여부 확인."""

    def __init__(self, slots: int = MAX_SANDBOX_JOBS, cache_s: float = 10.0):
        self.slots = threading.BoundedSemaphore(slots)
        self.cache_s = cache_s
        self._lock = threading.Lock()
        self._cache: tuple[float, dict] | None = None

    def health(self) -> dict:
        with self._lock:
            now = time.monotonic()
            if self._cache and now - self._cache[0] < self.cache_s:
                return self._cache[1]
            try:
                h = runner_health()
            except Exception as e:  # 잘못된 DEVACADEMY_RUNNER 값 등
                h = {"mode": None, "available": False, "isolated": False, "images": {}, "error": str(e)}
            self._cache = (now, h)
            return h

    def available(self, language: str) -> tuple[bool, str]:
        h = self.health()
        if h.get("error"):
            return False, h["error"]
        if h.get("mode") == "docker":
            if not h.get("images"):
                return False, "Docker를 사용할 수 없다"
            if not h["images"].get(language):
                detail = h.get("docker", "")
                return False, f"{language} 실행 이미지가 없거나 Docker를 사용할 수 없다 ({detail})".replace(" ()", "")
            return True, ""
        tool = "javac" if language == "java" else "cargo"
        if shutil.which(tool) is None:
            return False, f"{tool}를 찾을 수 없다 (local-unsafe 실행 방식)"
        return True, ""

    def require(self, language: str) -> None:
        ok, detail = self.available(language)
        if not ok:
            raise runner_unavailable(f"코드 실행 환경을 사용할 수 없다: {detail}")

    @contextmanager
    def slot(self) -> Iterator[None]:
        with self.slots:
            yield


class AppState:
    def __init__(self, content_dir: Path, data_dir: Path):
        self.content_dir = Path(content_dir).resolve()
        self.data_dir = Path(data_dir).resolve()
        self.version = __version__
        self.store = Store(self.data_dir / "learner.db")
        self.runner = RunnerGate()
        self._reload_lock = threading.Lock()
        self.content = ContentState(self.content_dir)

    @property
    def repo(self) -> ContentRepository:
        return self.content.repo

    @property
    def backups_dir(self) -> Path:
        return self.data_dir / "backups"

    def reload_content(self) -> ContentState:
        with self._reload_lock:
            fresh = ContentState(self.content_dir)
            self.content = fresh
            return fresh


def default_dirs(content_dir: Path | str | None, data_dir: Path | str | None) -> tuple[Path, Path]:
    return (Path(content_dir) if content_dir else config.content_dir(),
            Path(data_dir) if data_dir else config.data_dir())
