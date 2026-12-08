"""문제 유형별 채점.

채점 방식(grading.mode)
    stdio         표준 입출력 비교
    unit_test     메서드·함수 단위 테스트 (Java: JUnit Jupiter, Rust: cargo 통합 테스트)
    test_quality  학습자가 작성한 테스트를 올바른 구현과 결함(변이) 구현에 실행해 검출력을 평가
    quiz          정답이 정해진 개념 평가 (샌드박스 불필요)
    rubric        자가 점검 체크리스트 (자동 판정 없음)

모든 함수는 JSON으로 직렬화할 수 있는 dict를 돌려준다. 결과 형식은 docs/TEST_SPEC.md 참고.
평가(hidden) 테스트의 세부 내용을 가리는 일은 API 계층이 맡는다.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from . import toolchains as tc
from .sandbox import Limits, Sandbox, SandboxError, open_sandbox

MAX_FILE_BYTES = 256 * 1024
MAX_FILES = 40


@dataclass
class StdioCase:
    name: str
    group: str  # public | hidden
    stdin: str
    expected: str


@dataclass
class ExerciseBundle:
    """채점에 필요한 문제 데이터 묶음. 콘텐츠 저장소가 만들어 채점기에 넘긴다."""

    id: str
    language: str  # java | rust
    mode: str
    limits: Limits
    editable: list[str]
    readonly_files: dict[str, str] = field(default_factory=dict)
    compare: str = "lines"
    pass_score: int = 100
    tests_public: dict[str, str] = field(default_factory=dict)
    tests_hidden: dict[str, str] = field(default_factory=dict)
    cases: list[StdioCase] = field(default_factory=list)
    reference_files: dict[str, str] = field(default_factory=dict)
    mutants: list[dict] = field(default_factory=list)  # {id, description, files}
    min_killed: int | None = None
    static_checks: list[dict] = field(default_factory=list)
    quiz: dict | None = None


class SubmissionError(ValueError):
    """제출 형식이 잘못되었을 때 (채점 이전 단계)."""


# ───────────────────────── 공통 도우미 ─────────────────────────

def normalize_output(text: str, compare: str = "lines") -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if compare == "tokens":
        return " ".join(text.split())
    lines = [ln.rstrip() for ln in text.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def _clip(text: str, limit: int = 4000) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... ({len(text) - limit}자 생략)"


def sanitize_submission(bundle: ExerciseBundle, files: dict[str, str]) -> dict[str, str]:
    """제출 파일에서 편집 대상 파일만 받아들이고 읽기 전용 파일은 원본으로 고정한다."""
    if not isinstance(files, dict):
        raise SubmissionError("files는 {경로: 내용} 형태여야 한다")
    if len(files) > MAX_FILES:
        raise SubmissionError(f"파일 수가 너무 많다 (최대 {MAX_FILES}개)")
    clean: dict[str, str] = {}
    for path in bundle.editable:
        if path not in files:
            raise SubmissionError(f"제출에 필요한 파일이 없다: {path}")
        content = files[path]
        if not isinstance(content, str):
            raise SubmissionError(f"파일 내용은 문자열이어야 한다: {path}")
        if len(content.encode("utf-8")) > MAX_FILE_BYTES:
            raise SubmissionError(f"파일이 너무 크다 (최대 {MAX_FILE_BYTES // 1024}KB): {path}")
        clean[path] = content
    clean.update(bundle.readonly_files)
    return clean


def strip_comments(source: str) -> str:
    """정적 검사를 위해 주석을 지운다. 문자열 리터럴 안의 //, /* 는 보존한다."""
    out: list[str] = []
    i, n = 0, len(source)
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if ch == '"':
            j = i + 1
            while j < n and source[j] != '"':
                j += 2 if source[j] == "\\" else 1
            out.append(source[i:j + 1])
            i = j + 1
        elif ch == "'" and re.match(r"'(\\.|[^\\'\n])'", source[i:i + 4]):
            m = re.match(r"'(\\.|[^\\'\n])'", source[i:i + 4])
            out.append(m.group(0))
            i += len(m.group(0))
        elif ch == "/" and nxt == "/":
            j = source.find("\n", i)
            i = n if j < 0 else j
        elif ch == "/" and nxt == "*":
            j = source.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def run_static_checks(bundle: ExerciseBundle, files: dict[str, str]) -> list[dict]:
    results = []
    for check in bundle.static_checks:
        targets = check.get("files") or bundle.editable
        text = "\n".join(strip_comments(files.get(p, "")) for p in targets)
        count = len(re.findall(check["pattern"], text, flags=re.MULTILINE))
        kind = check["type"]
        if kind == "forbid_regex":
            passed, detail = count == 0, f"{count}회 발견"
        elif kind == "require_regex":
            passed, detail = count > 0, f"{count}회 발견"
        else:  # max_count
            limit = int(check.get("max", 0))
            passed, detail = count <= limit, f"{count}회 발견 (허용 {limit}회)"
        results.append({"id": check["id"], "description": check["description"], "passed": passed, "detail": detail})
    return results


def _base_result(sb: Sandbox | None, started: float) -> dict:
    return {
        "status": "internal_error", "score": 0, "passed": 0, "total": 0,
        "compile": {"ok": True, "output": "", "stage": None},
        "tests": [], "static_checks": [], "mutants": [], "message": "",
        "duration_ms": int((time.monotonic() - started) * 1000),
        "runner": {"mode": sb.mode if sb else None, "image": sb.image if sb else None},
    }


def _compile_failure(result: dict, comp: tc.CompileResult, stage: str, prefix: str = "") -> dict:
    result["compile"] = {"ok": False, "output": (prefix + comp.output).strip(), "stage": stage}
    if comp.infra_error:
        result["status"], result["message"] = "internal_error", comp.infra_error
    elif comp.timed_out:
        result["status"], result["message"] = "timeout", "컴파일 시간 초과"
    else:
        result["status"] = "compile_error"
        result["message"] = "컴파일 오류" if stage == "source" else "테스트와 제출 코드의 시그니처 불일치"
    return result


def _finish(result: dict, bundle: ExerciseBundle, enforce_static: bool) -> dict:
    tests = result["tests"]
    result["total"] = len(tests)
    result["passed"] = sum(1 for t in tests if t["status"] == "passed")
    result["score"] = (100 * result["passed"]) // result["total"] if result["total"] else 0
    static_ok = all(c["passed"] for c in result["static_checks"]) if enforce_static else True
    if result["total"] == 0:
        result["status"], result["message"] = "internal_error", "실행된 테스트가 없다"
    elif result["score"] >= bundle.pass_score and static_ok:
        result["status"] = "passed"
    else:
        result["status"] = "failed"
        if result["score"] >= bundle.pass_score and not static_ok:
            result["message"] = "테스트는 통과했지만 정적 검사 조건을 만족하지 못했다"
    return result


def _outcome_to_test(o: tc.CaseOutcome, group: str, test_id: str) -> dict:
    return {"id": test_id, "name": o.display_name or o.name, "group": group, "status": o.status,
            "message": o.message, "duration_ms": o.duration_ms}


def _java_sources(files: dict[str, str], prefix: str) -> dict[str, str]:
    return {f"{prefix}/{p}": c for p, c in files.items()}


def _java_stem(path: str) -> str:
    return path.rsplit("/", 1)[-1].removesuffix(".java")


def java_main_class(files: dict[str, str]) -> str:
    """실행할 진입점 클래스의 이름을 정한다.

    기본 패키지의 Main.java가 있으면 Main이다. 없고 하위 디렉터리에 Main.java가 있으면 디렉터리 경로를
    패키지로 본 정규화된 이름을 쓴다(app/Main.java → app.Main). 패키지 선언이 디렉터리와 다르면
    실제 java 명령과 마찬가지로 클래스를 찾지 못해 실행에 실패한다. 둘 다 없으면 main 메서드가 든
    첫 파일의 클래스 이름을 쓴다.
    """
    if "Main.java" in files:
        return "Main"
    nested = sorted((p for p in files if p.endswith("/Main.java")), key=lambda p: (p.count("/"), p))
    if nested:
        return nested[0].removesuffix(".java").replace("/", ".")
    for p, c in files.items():
        if p.endswith(".java") and re.search(r"static\s+void\s+main\s*\(", c):
            return _java_stem(p)
    return "Main"


# ───────────────────────── stdio ─────────────────────────

def _build_program(sb: Sandbox, language: str, files: dict[str, str], limits: Limits) -> tuple[tc.CompileResult, list[str]]:
    """실행 파일을 만든다. 반환: (컴파일 결과, 실행 명령)."""
    if language == "java":
        sb.put_files(_java_sources(files, "src"))
        sources = [f"src/{p}" for p in files if p.endswith(".java")]
        comp = tc.java_compile(sb, sources, "out/main", limits)
        argv = ["java", *tc.java_runtime_flags(limits), "-cp", "out/main", java_main_class(files)]
        return comp, argv
    sb.put_files({"Cargo.toml": tc.CARGO_TOML, **files})
    if "src/main.rs" not in files:
        return tc.CompileResult(False, "src/main.rs 파일이 없다"), []
    comp = tc.cargo(sb, ["build"], limits)
    exe = comp.executables.get("bin:exercise", "")
    if comp.ok and not exe:
        return tc.CompileResult(False, "실행 파일을 찾지 못했다"), []
    return comp, [exe]


def _grade_stdio(sb: Sandbox, bundle: ExerciseBundle, files: dict[str, str], scope: str, result: dict) -> dict:
    comp, argv = _build_program(sb, bundle.language, files, bundle.limits)
    if not comp.ok:
        return _compile_failure(result, comp, "source")
    result["compile"]["output"] = comp.output
    cases = [c for c in bundle.cases if scope == "all" or c.group == "public"]
    dead = False
    for case in cases:
        test = {"id": f"{case.group}/{case.name}", "name": case.name, "group": case.group, "status": "skipped",
                "message": "", "duration_ms": 0, "stdin": _clip(case.stdin, 2000), "expected": _clip(case.expected, 2000),
                "actual": ""}
        if dead:
            test["message"] = "샌드박스가 종료되어 실행하지 못했다"
            result["tests"].append(test)
            continue
        r = sb.exec(argv, stdin=case.stdin, timeout_s=bundle.limits.run_timeout_s, max_output=max(bundle.limits.output_bytes, len(case.expected.encode()) * 2 + 4096))
        test["duration_ms"] = r.duration_ms
        test["actual"] = _clip(r.stdout, 2000)
        if r.infra_error:
            test["status"], test["message"] = "error", r.infra_error
            dead = True
        elif r.timed_out:
            test["status"], test["message"] = "timeout", f"제한 시간 {bundle.limits.run_timeout_s}초 초과"
        elif r.exit_code != 0:
            test["status"] = "error"
            test["message"] = f"런타임 오류 (종료 코드 {r.exit_code})\n{_clip(r.stderr.strip(), 1500)}"
        elif r.stdout_truncated:
            test["status"], test["message"] = "failed", "출력이 크기 제한을 넘었다"
        elif normalize_output(r.stdout, bundle.compare) == normalize_output(case.expected, bundle.compare):
            test["status"] = "passed"
        else:
            test["status"], test["message"] = "failed", "출력이 기대값과 다르다"
        result["tests"].append(test)
    return _finish(result, bundle, enforce_static=scope == "all")


# ───────────────────────── unit_test ─────────────────────────

def _grade_unit_test(sb: Sandbox, bundle: ExerciseBundle, files: dict[str, str], scope: str, result: dict) -> dict:
    groups = {"public": bundle.tests_public}
    if scope == "all":
        groups["hidden"] = bundle.tests_hidden
    if bundle.language == "java":
        return _grade_unit_test_java(sb, bundle, files, groups, result, scope)
    return _grade_unit_test_rust(sb, bundle, files, groups, result, scope)


def _grade_unit_test_java(sb, bundle, files, groups, result, scope) -> dict:
    limits = bundle.limits
    sb.put_files(_java_sources(files, "src"))
    comp = tc.java_compile(sb, [f"src/{p}" for p in files if p.endswith(".java")], "out/main", limits)
    if not comp.ok:
        return _compile_failure(result, comp, "source")
    result["compile"]["output"] = comp.output
    test_files: dict[str, str] = {}
    class_group: dict[str, str] = {}
    for group, tests in groups.items():
        for path, content in tests.items():
            test_files[f"tests/{group}/{path}"] = content
            class_group[_java_stem(path)] = group
    sb.put_files(test_files)
    comp = tc.java_compile(sb, [p for p in test_files if p.endswith(".java")], "out/test", limits,
                           classpath=["out/main", sb.junit_jar])
    if not comp.ok:
        return _compile_failure(result, comp, "tests",
                                "테스트 코드가 제출한 코드와 함께 컴파일되지 않는다. 문제에서 요구한 클래스·메서드 이름, 인자와 반환 타입을 확인한다.\n\n")
    outcomes, proc = tc.java_run_junit(sb, ["out/main", "out/test"], "out/test", limits)
    if outcomes is None:
        if proc.timed_out:
            result["status"], result["message"] = "timeout", "테스트 실행 전체가 제한 시간을 넘었다"
        else:
            result["status"] = "internal_error"
            result["message"] = proc.infra_error or f"테스트 보고서를 얻지 못했다\n{_clip((proc.stdout + proc.stderr).strip(), 1500)}"
        return result
    for o in outcomes:
        group = class_group.get(o.class_name, "public")
        result["tests"].append(_outcome_to_test(o, group, f"{group}/{o.class_name}.{o.name}"))
    result["tests"].sort(key=lambda t: (t["group"] != "public", t["id"]))
    return _finish(result, bundle, enforce_static=scope == "all")


def _rust_test_layout(groups: dict[str, dict[str, str]]) -> tuple[dict[str, str], dict[str, str], dict[str, dict[str, str]]]:
    """통합 테스트 파일 배치. 반환: (파일, 타깃 이름→그룹, 타깃 이름→함수별 설명)."""
    files: dict[str, str] = {}
    target_group: dict[str, str] = {}
    docs: dict[str, dict[str, str]] = {}
    for group, tests in groups.items():
        for path, content in tests.items():
            stem = path.rsplit("/", 1)[-1].removesuffix(".rs")
            target = f"{group}_{stem}"
            files[f"tests/{target}.rs"] = content
            target_group[target] = group
            docs[target] = tc.rust_test_docs(content)
    return files, target_group, docs


def _grade_unit_test_rust(sb, bundle, files, groups, result, scope) -> dict:
    limits = bundle.limits
    sb.put_files({"Cargo.toml": tc.CARGO_TOML, **files})
    comp = tc.cargo(sb, ["build"], limits)
    if not comp.ok:
        return _compile_failure(result, comp, "source")
    result["compile"]["output"] = comp.output
    test_files, target_group, docs = _rust_test_layout(groups)
    sb.put_files(test_files)
    comp = tc.cargo(sb, ["test", "--no-run"], limits)
    if not comp.ok:
        return _compile_failure(result, comp, "tests",
                                "테스트 코드가 제출한 코드와 함께 컴파일되지 않는다. 문제에서 요구한 함수 이름, 인자와 반환 타입, pub 공개 여부를 확인한다.\n\n")
    for target in sorted(target_group, key=lambda t: (target_group[t] != "public", t)):
        exe = comp.executables.get(f"test:{target}")
        group = target_group[target]
        if not exe:
            result["status"], result["message"] = "internal_error", f"테스트 실행 파일을 찾지 못했다: {target}"
            return result
        outcomes, proc = tc.rust_run_test_binary(sb, exe, limits)
        if proc.infra_error:
            result["status"], result["message"] = "internal_error", proc.infra_error
            return result
        for o in outcomes:
            o.display_name = docs[target].get(o.name.split("::")[-1], o.name)
            result["tests"].append(_outcome_to_test(o, group, f"{group}/{target}::{o.name}"))
    return _finish(result, bundle, enforce_static=scope == "all")


# ───────────────────────── test_quality ─────────────────────────

def _run_learner_tests(sb: Sandbox, bundle: ExerciseBundle, impl_files: dict[str, str], test_files: dict[str, str],
                       variant: str, tests_compiled: bool) -> tuple[list[tc.CaseOutcome] | None, tc.CompileResult | None, str]:
    """구현 하나(impl_files)에 학습자 테스트를 실행한다. 반환: (결과, 컴파일 실패 정보, 실패 단계)."""
    limits = bundle.limits
    if bundle.language == "java":
        out_impl = f"out/impl_{variant}"
        sb.put_files(_java_sources(impl_files, f"impl_{variant}"))
        comp = tc.java_compile(sb, [f"impl_{variant}/{p}" for p in impl_files if p.endswith(".java")], out_impl, limits)
        if not comp.ok:
            return None, comp, "impl"
        if not tests_compiled:
            sb.put_files(_java_sources(test_files, "tests"))
            comp = tc.java_compile(sb, [f"tests/{p}" for p in test_files if p.endswith(".java")], "out/test", limits,
                                   classpath=[out_impl, sb.junit_jar])
            if not comp.ok:
                return None, comp, "tests"
        outcomes, proc = tc.java_run_junit(sb, [out_impl, "out/test"], "out/test", limits)
        if outcomes is None:
            if proc.timed_out:
                return [tc.CaseOutcome("(전체)", "timeout", "테스트 실행 전체가 제한 시간을 넘었다")], None, ""
            return None, tc.CompileResult(False, proc.infra_error or (proc.stdout + proc.stderr)[-1500:], infra_error=proc.infra_error or "테스트 보고서를 얻지 못했다"), "run"
        return outcomes, None, ""
    # Rust: 같은 크레이트에서 src만 갈아 끼우고 다시 빌드한다.
    # 구현마다 빌드 디렉터리를 따로 써서 방금 실행한 테스트 실행 파일을 덮어쓰지 않게 한다.
    target_dir = f"target_{variant}"
    sb.put_files({"Cargo.toml": tc.CARGO_TOML, **impl_files, **test_files})
    comp = tc.cargo(sb, ["build"], limits, target_dir=target_dir)
    if not comp.ok:
        return None, comp, "impl"
    comp = tc.cargo(sb, ["test", "--no-run"], limits, target_dir=target_dir)
    if not comp.ok:
        return None, comp, "tests"
    outcomes: list[tc.CaseOutcome] = []
    for key in sorted(k for k in comp.executables if k.startswith("test:")):
        target = key.split(":", 1)[1]
        source = test_files.get(f"tests/{target}.rs", "")
        docs = tc.rust_test_docs(source)
        got, proc = tc.rust_run_test_binary(sb, comp.executables[key], limits)
        if proc.infra_error:
            return None, tc.CompileResult(False, proc.infra_error, infra_error=proc.infra_error), "run"
        for o in got:
            o.display_name = docs.get(o.name.split("::")[-1], o.name)
            o.class_name = target
        outcomes += got
    sb.remove([target_dir])  # tmpfs 사용량을 구현 하나 분량으로 유지한다
    return outcomes, None, ""


def _grade_test_quality(sb: Sandbox, bundle: ExerciseBundle, files: dict[str, str], scope: str, result: dict) -> dict:
    test_files = {p: c for p, c in files.items() if p in bundle.editable}
    outcomes, comp, stage = _run_learner_tests(sb, bundle, bundle.reference_files, test_files, "ref", tests_compiled=False)
    if comp is not None:
        if stage == "tests":
            return _compile_failure(result, comp, "source")
        result["status"] = "internal_error"
        result["message"] = f"기준 구현을 준비하지 못했다 ({stage}): {comp.infra_error or comp.output[:500]}"
        return result
    for o in outcomes:
        result["tests"].append(_outcome_to_test(o, "public", f"reference/{o.class_name}.{o.name}"))
    result["total"] = len(outcomes)
    result["passed"] = sum(1 for o in outcomes if o.status == "passed")
    if not outcomes:
        result["status"], result["message"] = "failed", "작성된 테스트가 없다. 테스트를 하나 이상 작성한다."
        return result
    if result["passed"] != result["total"]:
        result["status"] = "failed"
        result["message"] = "작성한 테스트 중 일부가 올바른 구현에서 실패한다. 명세를 다시 읽고 기대값을 확인한다."
        return result
    if scope != "all":
        result["status"] = "passed"
        result["score"] = 100
        result["message"] = "작성한 테스트가 올바른 구현에서 모두 통과한다. 제출하면 결함 구현 검출 여부를 평가한다."
        return result
    killed = 0
    for mutant in bundle.mutants:
        impl = {**bundle.reference_files, **mutant["files"]}
        m_out, m_comp, m_stage = _run_learner_tests(sb, bundle, impl, test_files, mutant["id"],
                                                    tests_compiled=bundle.language == "java")
        if m_comp is not None:
            result["status"] = "internal_error"
            result["message"] = f"변이 {mutant['id']}를 실행하지 못했다 ({m_stage}): {m_comp.infra_error or m_comp.output[:500]}"
            return result
        is_killed = any(o.status in ("failed", "error", "timeout") for o in m_out)
        killed += int(is_killed)
        result["mutants"].append({"id": mutant["id"], "description": mutant["description"], "killed": is_killed})
    total_mutants = len(bundle.mutants)
    need = bundle.min_killed or total_mutants
    result["score"] = (100 * killed) // total_mutants if total_mutants else 0
    result["status"] = "passed" if killed >= need else "failed"
    result["message"] = f"결함 구현 {total_mutants}개 중 {killed}개를 검출했다 (통과 기준 {need}개)"
    return result


# ───────────────────────── 진입점 ─────────────────────────

def grade(bundle: ExerciseBundle, files: dict[str, str], *, scope: str = "all", mode: str | None = None) -> dict:
    """제출 파일을 채점한다. scope="public"이면 공개 테스트만 실행한다(실행 버튼)."""
    if bundle.mode not in ("stdio", "unit_test", "test_quality"):
        raise ValueError(f"코드 채점 대상이 아닌 방식: {bundle.mode}")
    started = time.monotonic()
    clean = sanitize_submission(bundle, files)
    sb: Sandbox | None = None
    result = _base_result(None, started)
    try:
        sb = open_sandbox(bundle.language, bundle.limits, mode)
        result = _base_result(sb, started)
        if scope == "all":
            result["static_checks"] = run_static_checks(bundle, clean)
        fn = {"stdio": _grade_stdio, "unit_test": _grade_unit_test, "test_quality": _grade_test_quality}[bundle.mode]
        result = fn(sb, bundle, clean, scope, result)
    except SandboxError as e:
        result["status"], result["message"] = "internal_error", str(e)
    finally:
        if sb is not None:
            sb.close()
    result["scope"] = scope
    result["duration_ms"] = int((time.monotonic() - started) * 1000)
    return result


def run_program(language: str, files: dict[str, str], stdin: str = "", *, limits: Limits | None = None,
                mode: str | None = None) -> dict:
    """프로그램을 컴파일하고 한 번 실행한다 (실행 버튼, 플레이그라운드, 예제 검증)."""
    limits = limits or Limits.for_language(language)
    started = time.monotonic()
    out = {"status": "internal_error", "compile": {"ok": True, "output": ""}, "stdout": "", "stderr": "",
           "exit_code": None, "timed_out": False, "truncated": False, "message": "", "runner": {"mode": None, "image": None}}
    if len(files) > MAX_FILES or any(len(c.encode("utf-8")) > MAX_FILE_BYTES for c in files.values()):
        out["message"] = "파일 수 또는 크기가 제한을 넘었다"
        return out
    sb: Sandbox | None = None
    try:
        sb = open_sandbox(language, limits, mode)
        out["runner"] = {"mode": sb.mode, "image": sb.image}
        comp, argv = _build_program(sb, language, files, limits)
        out["compile"] = {"ok": comp.ok, "output": comp.output}
        if not comp.ok:
            out["status"] = "internal_error" if comp.infra_error else ("timeout" if comp.timed_out else "compile_error")
            out["message"] = comp.infra_error or ""
        else:
            r = sb.exec(argv, stdin=stdin, timeout_s=limits.run_timeout_s, max_output=limits.output_bytes)
            out.update(stdout=r.stdout, stderr=r.stderr, exit_code=r.exit_code, timed_out=r.timed_out,
                       truncated=r.stdout_truncated or r.stderr_truncated)
            if r.infra_error:
                out["status"], out["message"] = "internal_error", r.infra_error
            elif r.timed_out:
                out["status"], out["message"] = "timeout", f"제한 시간 {limits.run_timeout_s}초 초과"
            elif r.exit_code != 0:
                out["status"] = "runtime_error"
            else:
                out["status"] = "ok"
    except SandboxError as e:
        out["message"] = str(e)
    finally:
        if sb is not None:
            sb.close()
    out["duration_ms"] = int((time.monotonic() - started) * 1000)
    return out


def example_files_for_run(language: str, files: dict[str, str]) -> dict[str, str]:
    """예제 디렉터리의 파일을 실행 배치로 바꾼다 (Rust: main.rs → src/main.rs)."""
    if language == "rust":
        return {(p if p.startswith("src/") else f"src/{p}"): c for p, c in files.items()}
    return dict(files)


def check_example(language: str, kind: str, files: dict[str, str], expected: dict, stdin: str = "",
                  *, mode: str | None = None) -> dict:
    """강의 예제가 선언한 대로 동작하는지 검증한다 (runnable / compile_error / runtime_error)."""
    run = run_program(language, example_files_for_run(language, files), stdin, mode=mode)
    problems: list[str] = []
    if run["status"] == "internal_error":
        problems.append(f"실행 환경 오류: {run['message']}")
    elif kind == "runnable":
        if run["status"] != "ok":
            problems.append(f"정상 실행되어야 하지만 상태가 {run['status']}이다")
        elif normalize_output(run["stdout"]) != normalize_output(expected.get("stdout", "")):
            problems.append("표준 출력이 expected.stdout과 다르다")
    elif kind == "compile_error":
        if run["status"] != "compile_error":
            problems.append(f"컴파일 오류가 나야 하지만 상태가 {run['status']}이다")
        for needle in expected.get("error_contains", []):
            if needle not in run["compile"]["output"]:
                problems.append(f"컴파일러 출력에 {needle!r}가 없다")
    elif kind == "runtime_error":
        if run["status"] != "runtime_error":
            problems.append(f"런타임 오류가 나야 하지만 상태가 {run['status']}이다")
        for needle in expected.get("error_contains", []):
            if needle not in run["stderr"]:
                problems.append(f"표준 오류에 {needle!r}가 없다")
        for needle in expected.get("stdout_contains", []):
            if needle not in run["stdout"]:
                problems.append(f"표준 출력에 {needle!r}가 없다")
    else:
        problems.append(f"알 수 없는 예제 종류: {kind}")
    return {"ok": not problems, "problems": problems, "run": run}


# ───────────────────────── quiz ─────────────────────────

def _normalize_answer(text: str, options: list[str]) -> str:
    lines = [" ".join(ln.split()) for ln in str(text).replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    while lines and lines[0] == "":
        lines.pop(0)
    out = "\n".join(lines)
    if "case_insensitive" in options:
        out = out.lower()
    if "ignore_all_whitespace" in options:
        out = "".join(out.split())
    return out


def grade_question(question: dict, given) -> bool:
    qtype = question["type"]
    answer = question["answer"]
    if given is None:
        return False
    if qtype == "single":
        value = given[0] if isinstance(given, list) and given else given
        return isinstance(value, str) and value == answer[0]
    if qtype == "multi":
        return isinstance(given, list) and sorted(set(map(str, given))) == sorted(answer)
    opts = question.get("normalize") or []
    value = given[0] if isinstance(given, list) and given else given
    if not isinstance(value, str):
        return False
    return _normalize_answer(value, opts) in {_normalize_answer(a, opts) for a in answer}


def grade_quiz(questions: list[dict], answers: dict, pass_score: int = 100) -> dict:
    """문항별 정오를 채점한다. answers: {문항 ID: 선택지 ID 목록 또는 답 문자열}."""
    items = []
    for q in questions:
        correct = grade_question(q, answers.get(q["id"]))
        items.append({"id": q["id"], "correct": correct, "given": answers.get(q["id"]),
                      "answer": q["answer"], "explanation": q["explanation"],
                      "unit": q.get("unit"), "concept": q.get("concept")})
    total = len(items)
    passed = sum(1 for i in items if i["correct"])
    score = (100 * passed) // total if total else 0
    return {"status": "passed" if total and score >= pass_score else "failed", "score": score,
            "passed": passed, "total": total, "questions": items}
