"""격리 실행 환경(샌드박스).

학습자가 작성한 코드는 신뢰할 수 없는 코드로 취급한다. 한 번의 채점 작업(job)마다 샌드박스를
하나 만들고, 그 안에서 컴파일과 실행을 여러 번 수행한 뒤 통째로 폐기한다.

DockerSandbox (기본)
    작업마다 컨테이너 하나. 네트워크 없음, 읽기 전용 루트 파일 시스템, tmpfs 작업 디렉터리,
    비특권 사용자, 모든 capability 제거, 메모리·CPU·프로세스 수 제한, 수명 제한.
    호스트 디렉터리는 마운트하지 않는다. 파일은 tar 스트림으로 표준 입력을 통해 넣는다.
    Docker 소켓은 컨테이너에 노출하지 않는다.

LocalSandbox (local-unsafe)
    호스트의 임시 디렉터리에서 직접 실행한다. 격리가 없으므로 자신이 작성한 코드나
    저장소의 모범 답안을 검증하는 개발 용도로만 쓴다. 기본값이 아니며 명시적으로 선택해야 한다.

컨테이너 격리가 절대적인 보안을 보장하지는 않는다. docs/ARCHITECTURE.md의 신뢰 경계 절을 참고한다.
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import tarfile
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from .. import config


@dataclass(frozen=True)
class Limits:
    """실행 제한. 문제의 environment.limits로 일부를 덮어쓸 수 있다."""

    compile_timeout_s: int = 60
    run_timeout_s: int = 10
    memory_mb: int = 512
    cpus: float = 2.0
    pids: int = 256
    output_bytes: int = 64 * 1024  # 실행 출력(stdout, stderr 각각) 상한
    compile_output_bytes: int = 1024 * 1024  # 컴파일러 출력 상한
    work_tmpfs_mb: int = 384
    job_ttl_s: int = 600  # 샌드박스의 최대 수명 (누수 방지 최후 수단)

    @staticmethod
    def for_language(language: str, overrides: dict | None = None) -> "Limits":
        base = {
            "java": dict(compile_timeout_s=60, memory_mb=512),
            "rust": dict(compile_timeout_s=120, memory_mb=1024, work_tmpfs_mb=640),
        }[language]
        for key in ("compile_timeout_s", "run_timeout_s", "memory_mb"):
            if overrides and overrides.get(key):
                base[key] = int(overrides[key])
        return Limits(**base)


@dataclass
class ExecResult:
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool = False
    duration_ms: int = 0
    stdout_truncated: bool = False
    stderr_truncated: bool = False
    # 샌드박스 자체가 실패한 경우 (docker 오류 등). 학습자 코드의 잘못이 아니다.
    infra_error: str | None = None

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and not self.timed_out and self.infra_error is None


class SandboxError(RuntimeError):
    """샌드박스를 만들거나 사용할 수 없을 때."""


def _decode(data: bytes) -> str:
    return data.decode("utf-8", errors="replace")


class Sandbox:
    """채점 작업 하나가 쓰는 격리 실행 환경의 공통 인터페이스."""

    mode: str = "abstract"
    image: str | None = None
    path_sep: str = ":"  # 클래스패스 구분자
    junit_jar: str = config.JUNIT_JAR_CONTAINER
    exe_suffix: str = ""

    def __enter__(self) -> "Sandbox":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def put_files(self, files: dict[str, str | bytes]) -> None:  # pragma: no cover - 인터페이스
        raise NotImplementedError

    def exec(self, argv: list[str], *, stdin: str | bytes | None = None, timeout_s: float = 10,
             max_output: int = 64 * 1024, env: dict[str, str] | None = None) -> ExecResult:  # pragma: no cover
        raise NotImplementedError

    def read_file(self, path: str, max_bytes: int = 2 * 1024 * 1024) -> str | None:  # pragma: no cover
        raise NotImplementedError

    def remove(self, paths: list[str]) -> None:  # pragma: no cover
        raise NotImplementedError

    def close(self) -> None:  # pragma: no cover
        raise NotImplementedError


# ───────────────────────── Docker ─────────────────────────

_DOCKER_CHECK: dict = {"at": 0.0, "ok": False, "detail": ""}
_DOCKER_LOCK = threading.Lock()


def docker_status(max_age_s: float = 15.0) -> tuple[bool, str]:
    """Docker 데몬 사용 가능 여부를 짧게 캐시해 돌려준다."""
    with _DOCKER_LOCK:
        now = time.monotonic()
        if now - _DOCKER_CHECK["at"] < max_age_s and _DOCKER_CHECK["at"] > 0:
            return _DOCKER_CHECK["ok"], _DOCKER_CHECK["detail"]
        try:
            p = subprocess.run(["docker", "version", "--format", "{{.Server.Version}}"],
                               capture_output=True, timeout=15)
            ok = p.returncode == 0
            detail = _decode(p.stdout).strip() if ok else _decode(p.stderr).strip()[:300]
        except FileNotFoundError:
            ok, detail = False, "docker 명령을 찾을 수 없다"
        except subprocess.TimeoutExpired:
            ok, detail = False, "docker 데몬이 응답하지 않는다"
        _DOCKER_CHECK.update(at=now, ok=ok, detail=detail)
        return ok, detail


def docker_image_exists(image: str) -> bool:
    try:
        p = subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}", image],
                           capture_output=True, timeout=15)
        return p.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def docker_run_args(name: str, image: str, limits: Limits) -> list[str]:
    """샌드박스 컨테이너를 만드는 docker run 인자. 보안 관련 플래그는 여기 한 곳에서만 정한다."""
    return [
        "docker", "run", "--detach", "--rm", "--init",
        "--name", name,
        "--label", "devacademy.sandbox=1",
        "--network", "none",                      # 외부 네트워크 차단
        "--memory", f"{limits.memory_mb}m",       # 메모리 제한 (tmpfs 사용량 포함)
        "--memory-swap", f"{limits.memory_mb}m",  # 스왑 사용 금지
        "--cpus", str(limits.cpus),
        "--pids-limit", str(limits.pids),         # 프로세스(스레드) 수 제한
        "--read-only",                            # 루트 파일 시스템 읽기 전용
        "--tmpfs", f"/work:rw,exec,nosuid,nodev,size={limits.work_tmpfs_mb}m,uid=10001,gid=10001,mode=0700",
        "--tmpfs", "/tmp:rw,exec,nosuid,nodev,size=128m,mode=1777",
        "--cap-drop", "ALL",                      # 모든 capability 제거
        "--security-opt", "no-new-privileges",
        "--user", "10001:10001",                  # 비특권 사용자
        "--workdir", "/work",
        "--ulimit", "core=0",
        "--ulimit", "nofile=1024:1024",
        image, "sleep", str(limits.job_ttl_s),
    ]


class DockerSandbox(Sandbox):
    mode = "docker"
    path_sep = ":"
    junit_jar = config.JUNIT_JAR_CONTAINER

    def __init__(self, language: str, limits: Limits):
        self.language = language
        self.limits = limits
        self.image = config.IMAGES[language]
        self.name = f"da-run-{uuid.uuid4().hex[:16]}"
        self._closed = False
        self._dead: str | None = None
        ok, detail = docker_status()
        if not ok:
            raise SandboxError(f"Docker를 사용할 수 없다: {detail}")
        try:
            p = subprocess.run(docker_run_args(self.name, self.image, limits), capture_output=True, timeout=60)
        except subprocess.TimeoutExpired as e:
            raise SandboxError("샌드박스 컨테이너 시작 시간 초과") from e
        if p.returncode != 0:
            raise SandboxError(f"샌드박스 컨테이너를 시작하지 못했다: {_decode(p.stderr).strip()[:500]}")

    def put_files(self, files: dict[str, str | bytes]) -> None:
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            made_dirs: set[str] = set()
            for rel, content in sorted(files.items()):
                rel = _safe_rel(rel)
                data = content.encode("utf-8") if isinstance(content, str) else content
                parent = os.path.dirname(rel)
                parts = parent.split("/") if parent else []
                for i in range(1, len(parts) + 1):
                    d = "/".join(parts[:i])
                    if d not in made_dirs:
                        info = tarfile.TarInfo(d)
                        info.type = tarfile.DIRTYPE
                        info.mode = 0o755
                        info.mtime = int(time.time())
                        tar.addfile(info)
                        made_dirs.add(d)
                info = tarfile.TarInfo(rel)
                info.size = len(data)
                info.mode = 0o644
                info.mtime = int(time.time())
                tar.addfile(info, io.BytesIO(data))
        try:
            p = subprocess.run(["docker", "exec", "-i", self.name, "tar", "-xf", "-", "-C", "/work"],
                               input=buf.getvalue(), capture_output=True, timeout=60)
        except subprocess.TimeoutExpired as e:
            self._kill("파일 전송 시간 초과")
            raise SandboxError("샌드박스로 파일을 전송하지 못했다 (시간 초과)") from e
        if p.returncode != 0:
            raise SandboxError(f"샌드박스로 파일을 전송하지 못했다: {_decode(p.stderr).strip()[:300]}")

    def exec(self, argv: list[str], *, stdin: str | bytes | None = None, timeout_s: float = 10,
             max_output: int = 64 * 1024, env: dict[str, str] | None = None) -> ExecResult:
        if self._dead:
            return ExecResult(-1, "", "", infra_error=f"샌드박스가 종료되었다: {self._dead}")
        cmd = ["docker", "exec", "-i"]
        for k, v in (env or {}).items():
            cmd += ["-e", f"{k}={v}"]
        cmd += [self.name, "/opt/runner/bin/limited-run", str(max(1, int(round(timeout_s)))), str(int(max_output))]
        cmd += argv
        data = stdin.encode("utf-8") if isinstance(stdin, str) else (stdin or b"")
        started = time.monotonic()
        try:
            # 컨테이너 안의 timeout이 먼저 동작한다. 호스트 쪽 제한은 그것이 실패했을 때의 최후 수단이다.
            p = subprocess.run(cmd, input=data, capture_output=True, timeout=timeout_s + 15)
        except subprocess.TimeoutExpired:
            self._kill("실행 시간 초과 (호스트 측 강제 종료)")
            return ExecResult(137, "", "", timed_out=True, duration_ms=int((time.monotonic() - started) * 1000))
        out = p.stdout
        nl = out.find(b"\n")
        header = out[:nl].split() if nl >= 0 else []
        if len(header) != 7 or header[0] != b"LR1":
            detail = _decode(p.stderr).strip()[:300] or _decode(out[:200])
            if "No such container" in detail or "is not running" in detail:
                self._dead = "컨테이너가 사라졌다 (메모리 초과 또는 수명 만료 가능성)"
            return ExecResult(-1, "", "", infra_error=f"샌드박스 실행 실패: {detail}")
        code, ms, so, se, eo, ee = (int(x) for x in header[1:])
        body = out[nl + 1:]
        timed_out = code == 137 and ms >= int(timeout_s * 1000) - 200
        return ExecResult(
            exit_code=code,
            stdout=_decode(body[:eo]),
            stderr=_decode(body[eo:eo + ee]),
            timed_out=timed_out,
            duration_ms=ms,
            stdout_truncated=so > eo,
            stderr_truncated=se > ee,
        )

    def read_file(self, path: str, max_bytes: int = 2 * 1024 * 1024) -> str | None:
        r = self.exec(["cat", _safe_rel(path)], timeout_s=10, max_output=max_bytes)
        return r.stdout if r.exit_code == 0 and r.infra_error is None else None

    def remove(self, paths: list[str]) -> None:
        if paths:
            self.exec(["rm", "-rf", "--", *[_safe_rel(p) for p in paths]], timeout_s=10)

    def _kill(self, reason: str) -> None:
        self._dead = reason
        try:
            subprocess.run(["docker", "kill", self.name], capture_output=True, timeout=20)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        # 컨테이너 제거는 1초가량 걸리므로 응답을 막지 않도록 기다리지 않는다.
        # --rm과 수명 제한(sleep)이 제거 실패 시의 최후 수단이다.
        try:
            subprocess.Popen(["docker", "rm", "-f", self.name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            pass


# ───────────────────────── Local (unsafe) ─────────────────────────

class LocalSandbox(Sandbox):
    """격리 없는 로컬 실행. 개발·콘텐츠 검증 전용."""

    mode = "local-unsafe"
    image = None

    def __init__(self, language: str, limits: Limits):
        self.language = language
        self.limits = limits
        self.path_sep = os.pathsep
        self.junit_jar = str(config.JUNIT_JAR_LOCAL)
        self.exe_suffix = ".exe" if os.name == "nt" else ""
        if language == "java" and not config.JUNIT_JAR_LOCAL.exists():
            raise SandboxError(f"JUnit 실행기 jar가 없다: {config.JUNIT_JAR_LOCAL} (scripts/fetch_runner_deps.py 실행)")
        self.workdir = Path(tempfile.mkdtemp(prefix="da-run-"))

    def put_files(self, files: dict[str, str | bytes]) -> None:
        for rel, content in files.items():
            dest = self.workdir / _safe_rel(rel)
            dest.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, str):
                dest.write_text(content, encoding="utf-8", newline="\n")
            else:
                dest.write_bytes(content)

    def exec(self, argv: list[str], *, stdin: str | bytes | None = None, timeout_s: float = 10,
             max_output: int = 64 * 1024, env: dict[str, str] | None = None) -> ExecResult:
        full_env = dict(os.environ)
        full_env.update(env or {})
        data = stdin.encode("utf-8") if isinstance(stdin, str) else (stdin or b"")
        started = time.monotonic()
        kwargs: dict = {}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        try:
            proc = subprocess.Popen(argv, cwd=self.workdir, env=full_env, stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
        except FileNotFoundError as e:
            return ExecResult(127, "", str(e), infra_error=f"명령을 찾을 수 없다: {argv[0]}")
        timed_out = False
        try:
            out, err = proc.communicate(data, timeout=timeout_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            _kill_tree(proc)
            try:
                out, err = proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                out, err = b"", b""
        ms = int((time.monotonic() - started) * 1000)
        return ExecResult(
            exit_code=137 if timed_out else proc.returncode,
            stdout=_decode(out[:max_output]),
            stderr=_decode(err[:max_output]),
            timed_out=timed_out,
            duration_ms=ms,
            stdout_truncated=len(out) > max_output,
            stderr_truncated=len(err) > max_output,
        )

    def read_file(self, path: str, max_bytes: int = 2 * 1024 * 1024) -> str | None:
        p = self.workdir / _safe_rel(path)
        if not p.is_file():
            return None
        return _decode(p.read_bytes()[:max_bytes])

    def remove(self, paths: list[str]) -> None:
        for rel in paths:
            p = self.workdir / _safe_rel(rel)
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()

    def close(self) -> None:
        shutil.rmtree(self.workdir, ignore_errors=True)


def _kill_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    else:
        import signal
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def _safe_rel(rel: str) -> str:
    """샌드박스 작업 디렉터리 밖을 가리키는 경로를 거부한다."""
    norm = rel.replace("\\", "/")
    parts = [p for p in norm.split("/") if p not in ("", ".")]
    if norm.startswith("/") or ":" in norm or any(p == ".." for p in parts) or not parts:
        raise SandboxError(f"허용되지 않는 경로: {rel!r}")
    return "/".join(parts)


def open_sandbox(language: str, limits: Limits, mode: str | None = None) -> Sandbox:
    mode = mode or config.runner_mode()
    if mode == "docker":
        return DockerSandbox(language, limits)
    return LocalSandbox(language, limits)


def runner_health(mode: str | None = None) -> dict:
    """실행 관리자의 준비 상태. API의 /api/health가 사용한다."""
    mode = mode or config.runner_mode()
    if mode == "docker":
        ok, detail = docker_status()
        images = {lang: (docker_image_exists(img) if ok else False) for lang, img in config.IMAGES.items()}
        return {
            "mode": "docker",
            "available": ok and all(images.values()),
            "docker": detail,
            "images": images,
            "isolated": True,
        }
    return {
        "mode": "local-unsafe",
        "available": shutil.which("javac") is not None and shutil.which("cargo") is not None,
        "images": {},
        "isolated": False,
        "warning": "격리 없이 호스트에서 직접 실행한다. 신뢰할 수 없는 코드를 실행하지 말 것.",
    }
