"""언어별 컴파일·실행·테스트 실행 절차.

샌드박스(Sandbox) 위에서 동작하며 Docker와 로컬 실행 양쪽에서 같은 절차를 쓴다.
채점 정책(점수, 공개/평가 구분)은 grading.py가 담당하고 여기서는 도구 호출과 출력 해석만 한다.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from .sandbox import ExecResult, Limits, Sandbox

CARGO_TOML = """[package]
name = "exercise"
version = "0.1.0"
edition = "2024"

[dependencies]
"""

# 채점 시 디버그 정보를 생략해 컴파일 시간과 산출물 크기를 줄인다 (패닉 위치 정보는 유지된다)
CARGO_ENV = {
    "CARGO_PROFILE_DEV_DEBUG": "0",
    "CARGO_PROFILE_TEST_DEBUG": "0",
    "CARGO_INCREMENTAL": "0",
    "CARGO_TERM_COLOR": "never",
    "CARGO_NET_OFFLINE": "true",
}


@dataclass
class CompileResult:
    ok: bool
    output: str = ""
    timed_out: bool = False
    infra_error: str | None = None
    executables: dict[str, str] = field(default_factory=dict)  # Rust: 타깃 이름 → 실행 파일 경로


@dataclass
class CaseOutcome:
    """테스트 하나의 실행 결과 (도구 수준)."""

    name: str
    status: str  # passed | failed | error | timeout | skipped
    message: str = ""
    display_name: str = ""
    class_name: str = ""
    duration_ms: int = 0


def _trim(text: str, limit: int = 20000) -> str:
    text = text.replace("\r\n", "\n")
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... (출력이 길어 {len(text) - limit}자 생략)"


# ───────────────────────── Java ─────────────────────────

JAVAC_FLAGS = ["-J-Duser.language=en", "-J-Duser.country=US", "-encoding", "UTF-8", "-proc:none", "-Xlint:-options"]


def java_runtime_flags(limits: Limits) -> list[str]:
    heap = max(64, limits.memory_mb // 2)
    return [f"-Xmx{heap}m", "-Xss16m", "-XX:+UseSerialGC", "-Dfile.encoding=UTF-8",
            "-Duser.language=en", "-Duser.country=US"]


def java_compile(sb: Sandbox, sources: list[str], out_dir: str, limits: Limits,
                 classpath: list[str] | None = None) -> CompileResult:
    if not sources:
        return CompileResult(False, "컴파일할 Java 소스 파일이 없다")
    argv = ["javac", *JAVAC_FLAGS, "-d", out_dir]
    if classpath:
        argv += ["-cp", sb.path_sep.join(classpath)]
    argv += sorted(sources)
    r = sb.exec(argv, timeout_s=limits.compile_timeout_s, max_output=limits.compile_output_bytes)
    return _compile_result(r, (r.stdout + r.stderr).strip())


def _compile_result(r: ExecResult, output: str) -> CompileResult:
    if r.infra_error:
        return CompileResult(False, r.infra_error, infra_error=r.infra_error)
    if r.timed_out:
        return CompileResult(False, "컴파일 시간 초과", timed_out=True)
    return CompileResult(r.exit_code == 0, _trim(output))


def java_run_main(sb: Sandbox, classpath: list[str], main_class: str, stdin: str, limits: Limits) -> ExecResult:
    argv = ["java", *java_runtime_flags(limits), "-cp", sb.path_sep.join(classpath), main_class]
    return sb.exec(argv, stdin=stdin, timeout_s=limits.run_timeout_s, max_output=limits.output_bytes)


def java_run_junit(sb: Sandbox, classpath: list[str], scan_dir: str, limits: Limits,
                   reports_dir: str = "reports") -> tuple[list[CaseOutcome] | None, ExecResult]:
    """JUnit Platform Console Launcher로 scan_dir의 테스트를 실행하고 XML 보고서를 해석한다.

    반환: (테스트별 결과 또는 None, 실행기 프로세스 결과). None이면 보고서를 얻지 못한 것이다.
    """
    sb.remove([reports_dir])
    per_test = max(1, limits.run_timeout_s)
    argv = ["java", *java_runtime_flags(limits), "-jar", sb.junit_jar, "execute"]
    for cp in classpath:
        argv += ["--class-path", cp]
    argv += [
        "--scan-class-path", scan_dir,
        "--reports-dir", reports_dir,
        "--details", "none", "--disable-banner", "--disable-ansi-colors",
        # 테스트 하나가 멈추더라도 나머지를 계속 평가하도록 테스트별 제한 시간을 건다
        "--config", f"junit.jupiter.execution.timeout.default={per_test}s",
        "--config", "junit.jupiter.execution.timeout.thread.mode.default=SEPARATE_THREAD",
    ]
    # 전체 실행 제한: 테스트 수를 모르므로 넉넉하게 잡되 상한을 둔다
    total_timeout = min(300, per_test * 6 + 30)
    r = sb.exec(argv, timeout_s=total_timeout, max_output=limits.output_bytes)
    if r.infra_error:
        return None, r
    xml_text = sb.read_file(f"{reports_dir}/TEST-junit-jupiter.xml")
    if not xml_text:
        return None, r
    try:
        return parse_junit_xml(xml_text), r
    except ET.ParseError:
        return None, r


_DISPLAY_RE = re.compile(r"display-name:\s*(.*)")


def parse_junit_xml(xml_text: str) -> list[CaseOutcome]:
    root = ET.fromstring(xml_text)
    outcomes: list[CaseOutcome] = []
    for case in root.iter("testcase"):
        method = (case.get("name") or "").split("(")[0]
        class_name = case.get("classname") or ""
        display = method
        sysout = case.find("system-out")
        if sysout is not None and sysout.text:
            m = _DISPLAY_RE.search(sysout.text)
            if m and m.group(1).strip():
                display = m.group(1).strip()
        status, message = "passed", ""
        failure, error, skipped = case.find("failure"), case.find("error"), case.find("skipped")
        if failure is not None:
            status = "failed"
            message = failure.get("message") or (failure.text or "").strip().split("\n")[0]
        elif error is not None:
            etype = error.get("type") or ""
            emsg = error.get("message") or ""
            status = "timeout" if "TimeoutException" in etype or "timed out after" in emsg else "error"
            message = f"{etype.split('.')[-1]}: {emsg}".strip(": ")
            if status == "error" and error.text:
                # 예외 발생 위치를 알 수 있도록 스택 트레이스 앞부분을 덧붙인다
                frames = [ln.strip() for ln in error.text.strip().split("\n")[1:6] if ln.strip().startswith("at ")]
                frames = [f for f in frames if "org.junit." not in f and "java.base/" not in f][:3]
                if frames:
                    message += "\n" + "\n".join(frames)
        elif skipped is not None:
            status = "skipped"
            message = skipped.get("message") or ""
        try:
            ms = int(float(case.get("time") or 0) * 1000)
        except ValueError:
            ms = 0
        outcomes.append(CaseOutcome(name=method, status=status, message=_trim(message, 2000),
                                    display_name=display, class_name=class_name.split("$")[0], duration_ms=ms))
    return outcomes


# ───────────────────────── Rust ─────────────────────────

def _cargo_messages(stdout: str) -> tuple[str, dict[str, str], dict[str, str]]:
    """cargo --message-format=json 출력에서 (진단 문자열, 테스트 실행 파일, bin 실행 파일)을 뽑는다."""
    rendered: list[str] = []
    tests: dict[str, str] = {}
    bins: dict[str, str] = {}
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        reason = msg.get("reason")
        if reason == "compiler-message":
            text = (msg.get("message") or {}).get("rendered")
            if text:
                rendered.append(text.rstrip())
        elif reason == "compiler-artifact" and msg.get("executable"):
            target = msg.get("target") or {}
            kinds = target.get("kind") or []
            if "test" in kinds:
                tests[target.get("name", "")] = msg["executable"]
            elif "bin" in kinds and not (msg.get("profile") or {}).get("test"):
                bins[target.get("name", "")] = msg["executable"]
    return "\n\n".join(rendered), tests, bins


def cargo(sb: Sandbox, args: list[str], limits: Limits, target_dir: str | None = None) -> CompileResult:
    """cargo 하위 명령을 오프라인으로 실행한다. target_dir을 주면 빌드 산출물을 그 디렉터리에 둔다."""
    argv = ["cargo", *args, "--offline", "--message-format=json"]
    env = dict(CARGO_ENV)
    if target_dir:
        argv += ["--target-dir", target_dir]
    r = sb.exec(argv, timeout_s=limits.compile_timeout_s, max_output=limits.compile_output_bytes, env=env)
    diagnostics, tests, bins = _cargo_messages(r.stdout)
    if r.infra_error:
        return CompileResult(False, r.infra_error, infra_error=r.infra_error)
    if r.timed_out:
        return CompileResult(False, "컴파일 시간 초과", timed_out=True)
    ok = r.exit_code == 0
    output = diagnostics
    if not ok and not diagnostics.strip():
        # 매니페스트 오류 등 rustc 진단이 아닌 실패는 cargo의 표준 오류에만 나온다
        output = r.stderr.strip()
    res = CompileResult(ok, _trim(output))
    res.executables = {**{f"test:{k}": v for k, v in tests.items()}, **{f"bin:{k}": v for k, v in bins.items()}}
    return res


# libtest 결과 줄. `#[should_panic]` 테스트는 이름 뒤에 " - should panic"이 붙고, 사유가 있는 무시는 "ignored, 사유"로 나온다.
_TEST_LINE = re.compile(r"^test (\S+)(?: - should panic)? \.\.\. (ok|FAILED|ignored)(?:,[^\n]*)?\s*$", re.MULTILINE)
_FAIL_BLOCK = re.compile(r"^---- (\S+) stdout ----\n(.*?)(?=^---- \S+ stdout ----\n|^failures:\n|\Z)", re.MULTILINE | re.DOTALL)
_DOC_TEST = re.compile(r"((?:^[ \t]*///[^\n]*\n)+)(?:^[ \t]*#\[[^\n]*\]\s*\n)*^[ \t]*(?:pub\s+)?fn\s+(\w+)", re.MULTILINE)


def rust_test_docs(source: str) -> dict[str, str]:
    """테스트 함수 위의 `/// 설명` 문서 주석을 함수 이름별로 모은다."""
    docs: dict[str, str] = {}
    for m in _DOC_TEST.finditer(source):
        lines = [ln.strip()[3:].strip() for ln in m.group(1).strip().split("\n")]
        text = " ".join(ln for ln in lines if ln)
        if text:
            docs[m.group(2)] = text
    return docs


def rust_run_test_binary(sb: Sandbox, exe: str, limits: Limits) -> tuple[list[CaseOutcome], ExecResult]:
    """통합 테스트 실행 파일 하나를 실행하고 libtest의 기본(pretty) 출력을 해석한다."""
    listing = sb.exec([exe, "--list", "--format", "terse"], timeout_s=20, max_output=256 * 1024)
    names = [ln.rsplit(": test", 1)[0] for ln in listing.stdout.splitlines() if ln.endswith(": test")]
    total_timeout = min(300, limits.run_timeout_s * 6 + 30)
    r = sb.exec([exe, "--test-threads=1"], timeout_s=total_timeout, max_output=max(limits.output_bytes, 256 * 1024),
                env={"RUST_BACKTRACE": "0"})
    results = {m.group(1): m.group(2) for m in _TEST_LINE.finditer(r.stdout)}
    blocks = {m.group(1): m.group(2).strip() for m in _FAIL_BLOCK.finditer(r.stdout)}
    outcomes: list[CaseOutcome] = []
    hit_unknown = False
    for name in names or list(results):
        res = results.get(name)
        if res == "ok":
            outcomes.append(CaseOutcome(name, "passed"))
        elif res == "FAILED":
            msg = blocks.get(name, "")
            msg = re.sub(r"\nnote: run with `RUST_BACKTRACE=1`[^\n]*", "", msg).strip()
            outcomes.append(CaseOutcome(name, "failed", _trim(msg, 2000)))
        elif res == "ignored":
            outcomes.append(CaseOutcome(name, "skipped"))
        else:
            # 결과 줄이 없다: 실행 파일이 중간에 멈췄거나 죽었다. 순차 실행이므로 첫 누락 테스트가 원인이다.
            if not hit_unknown:
                hit_unknown = True
                if r.timed_out:
                    outcomes.append(CaseOutcome(name, "timeout", "제한 시간 안에 끝나지 않았다"))
                else:
                    tail = (r.stderr.strip() or r.stdout.strip())[-600:]
                    outcomes.append(CaseOutcome(name, "error", f"테스트 프로세스가 비정상 종료했다 (종료 코드 {r.exit_code})\n{tail}"))
            else:
                outcomes.append(CaseOutcome(name, "skipped", "앞선 테스트에서 실행이 중단되어 실행되지 않았다"))
    return outcomes, r
