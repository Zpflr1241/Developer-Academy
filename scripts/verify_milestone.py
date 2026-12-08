#!/usr/bin/env python
"""Milestone 1 객관적 완료 판정 스크립트.

실제 파일, 콘텐츠 스키마, 빌드 결과, 테스트 결과를 직접 확인한다. 각 게이트는 실제 명령을 실행해
그 종료 코드와 출력으로 판정하며, 실행하지 못했거나 건너뛴 게이트는 통과로 계산하지 않는다.

Milestone 1 완료 조건 (MASTER_SPEC 19~21장, 사용자 목표)
    G01 specs               전체 제작 명세 문서와 기계 판독용 작업 상태 파일
    G02 curriculum_plan     전체 교육과정 명세와 300문제 제작 계획 (수량·분포·DAG)
    G03 content_schema      저장소 구조와 콘텐츠 스키마, 전체 콘텐츠 정적 검증
    G04 grader              Java·Rust 채점기 (채점 방식별 실채점, 샌드박스 격리·자원 제한)
    G05 representative_java Java 대표 단원 완성 (모범 답안·시작 코드·변이·예제 실제 실행 검증)
    G06 representative_rust Rust 대표 단원 완성
    G07 backend             API 서버와 학습자 데이터 저장소 테스트
    G08 frontend            웹 프런트엔드 타입 검사·린트·빌드·단위 테스트
    G09 integration         실제 콘텐츠로 교재 열람부터 제출·채점까지 통합 테스트 (P0 기능 9개)
    G10 backup_restore      학습 데이터 저장 및 백업·복원 검증
    G11 e2e_browser         실제 브라우저에서의 주요 사용자 흐름
    G12 hygiene             민감 정보·자리 표시자 없음, Git 체크포인트, 의존성 버전 고정

사용법
    python scripts/verify_milestone.py                # 전체
    python scripts/verify_milestone.py --only G02,G03 # 일부만 (전체 판정은 "미완료"로 기록)
    python scripts/verify_milestone.py --list

결과
    progress/verification/<UTC시각>/report.json, logs/*.log   실행별 증거
    progress/milestone1.json                                   가장 최근 전체 실행의 요약
종료 코드: 모든 게이트 통과 0, 그 외 1.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "platform" / "server"
WEB = ROOT / "platform" / "web"
PYTHON = SERVER / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
NPM = "npm.cmd" if os.name == "nt" else "npm"
NPX = "npx.cmd" if os.name == "nt" else "npx"

REQUIRED_DOCS = {
    "CLAUDE.md": 1500, "AGENTS.md": 2500, "README.md": 1500,
    "docs/LEARNER_PROFILE.md": 1200, "docs/CURRICULUM.md": 3000, "docs/CONTENT_SPEC.md": 3000,
    "docs/EXERCISE_SPEC.md": 3000, "docs/TEST_SPEC.md": 2500, "docs/PROJECT_SPEC.md": 2000,
    "docs/ARCHITECTURE.md": 4000, "docs/QUALITY_GATE.md": 2000, "docs/PROGRESS.md": 1500,
    "docs/API.md": 3000, "docs/AUTHORING_GUIDE.md": 1500,
}
# MASTER_SPEC 20장이 요구하는 결정 사항이 문서에 실제로 기록되어 있는지 확인하는 표지
REQUIRED_TOPICS = {
    "docs/ARCHITECTURE.md": ["기술 스택", "저장소 구조", "신뢰 경계", "채점 인터페이스", "라이선스"],
    "docs/PROGRESS.md": ["전체 제작 목표", "완료된 산출물", "검증을 완료한 산출물", "미완료 산출물", "기술적 부채", "다음 작업", "14일 제작 일정"],
    "docs/QUALITY_GATE.md": ["완료 판정", "verify_milestone"],
    "docs/TEST_SPEC.md": ["stdio", "unit_test", "test_quality", "quiz", "변이"],
    "CLAUDE.md": ["docs/", "verify_milestone", "파일 소유"],
    "AGENTS.md": ["검증", "체크리스트"],
}
STATUS_KEYS = ["goal", "decisions", "tasks", "completed", "verified", "incomplete", "tech_debt", "next_actions", "evidence"]
SCHEMAS = ["unit", "lesson", "example", "exercise", "quiz", "assessment", "curriculum-units", "exercise-plan", "program"]
REPRESENTATIVE = {"java": "J04", "rust": "R04"}
P0_FEATURES = [f"P0-{i}" for i in range(1, 10)]
SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "개인 키"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS 액세스 키"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"), "GitHub 토큰"),
    (re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_\-]{32,}\b"), "API 키"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"), "Slack 토큰"),
    (re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"), "하드코딩된 자격증명"),
    (re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b|anthropic\.com\b|users\.noreply\.github\.com\b)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|net|org|kr|io|co)\b"), "이메일 주소"),
    (re.compile(r"\b01[016789]-\d{3,4}-\d{4}\b"), "휴대전화 번호"),
]


class Gate:
    def __init__(self, gid: str, key: str, title: str, fn):
        self.id, self.key, self.title, self.fn = gid, key, title, fn


class Context:
    def __init__(self, run_dir: Path, runner: str):
        self.run_dir = run_dir
        self.logs = run_dir / "logs"
        self.logs.mkdir(parents=True, exist_ok=True)
        self.runner = runner
        self.cache: dict = {}

    def run(self, name: str, argv: list[str], cwd: Path = ROOT, timeout: int = 1800, env: dict | None = None) -> tuple[int, str]:
        """명령을 실행하고 출력 전체를 로그 파일에 남긴다. 반환: (종료 코드, 출력)."""
        log = self.logs / f"{name}.log"
        full_env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", CI="1", FORCE_COLOR="0", NO_COLOR="1")
        full_env.update(env or {})
        started = time.monotonic()
        try:
            p = subprocess.run(argv, cwd=cwd, env=full_env, capture_output=True, timeout=timeout)
            code = p.returncode
            out = (p.stdout + p.stderr).decode("utf-8", errors="replace")
        except subprocess.TimeoutExpired as e:
            code = 124
            out = ((e.stdout or b"") + (e.stderr or b"")).decode("utf-8", errors="replace") + f"\n[시간 초과: {timeout}초]"
        except FileNotFoundError as e:
            code, out = 127, f"명령을 찾을 수 없다: {e}"
        header = f"$ {' '.join(map(str, argv))}\n# cwd={cwd}\n# exit={code} elapsed={time.monotonic() - started:.1f}s\n\n"
        log.write_text(header + out, encoding="utf-8")
        return code, out


def check(checks: list[dict], name: str, ok: bool, detail: str = "") -> bool:
    checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:600]})
    return bool(ok)


def tail(text: str, n: int = 6) -> str:
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    return " / ".join(lines[-n:])


# ───────────────────────── 게이트 ─────────────────────────

def g_specs(ctx: Context) -> list[dict]:
    c: list[dict] = []
    for rel, min_chars in REQUIRED_DOCS.items():
        p = ROOT / rel
        if not check(c, f"문서 존재: {rel}", p.is_file(), "파일 없음"):
            continue
        text = p.read_text(encoding="utf-8")
        check(c, f"문서 분량: {rel}", len(text) >= min_chars, f"{len(text)}자 (최소 {min_chars}자)")
        body = re.sub(r"`[^`\n]*`", "", text)
        placeholder = re.search(r"\bTODO\b|\bTBD\b|\bFIXME\b|작성 예정|추후 작성", body)
        check(c, f"자리 표시자 없음: {rel}", not placeholder, placeholder.group(0) if placeholder else "")
        for topic in REQUIRED_TOPICS.get(rel, []):
            check(c, f"{rel}: '{topic}' 기록", topic in text, "해당 내용이 문서에 없다")
    status_path = ROOT / "progress" / "status.json"
    if check(c, "기계 판독용 작업 상태 파일: progress/status.json", status_path.is_file(), "파일 없음"):
        try:
            status = json.loads(status_path.read_text(encoding="utf-8"))
            missing = [k for k in STATUS_KEYS if k not in status]
            check(c, "status.json 필수 항목", not missing, f"누락: {missing}")
            check(c, "status.json 작업 목록", isinstance(status.get("tasks"), list) and len(status.get("tasks", [])) >= 10,
                  f"{len(status.get('tasks', []))}개")
        except json.JSONDecodeError as e:
            check(c, "status.json 구문", False, str(e))
    check(c, "원본 명세 보존: MASTER_SPEC.md", (ROOT / "MASTER_SPEC.md").is_file())
    return c


def g_curriculum_plan(ctx: Context) -> list[dict]:
    c: list[dict] = []
    code, out = ctx.run("G02-check_curriculum_plan", [str(PYTHON), "scripts/check_curriculum_plan.py", "--json"])
    try:
        result = json.loads(out[out.index("{"):])
    except ValueError:
        check(c, "계획 검증기 실행", False, tail(out))
        return c
    check(c, "계획 검증기 통과 (스키마, ID, 단원별 수량, 선수 단원 DAG, 일정)", code == 0 and result["ok"], "; ".join(result["errors"][:5]))
    total = result["stats"].get("total", {})
    st = result["stats"]
    check(c, "Java 정규 실습 문제 정확히 150개", st.get("java", {}).get("exercises") == 150, st.get("java", {}).get("exercises"))
    check(c, "Rust 정규 실습 문제 정확히 150개", st.get("rust", {}).get("exercises") == 150, st.get("rust", {}).get("exercises"))
    check(c, "전체 300문제", total.get("exercises") == 300, total.get("exercises"))
    check(c, "주 유형 분포 120/48/45/36/27/24",
          total.get("types") == {"implementation": 120, "concept": 48, "debugging": 45, "algorithm": 36, "review": 27, "testing": 24},
          json.dumps(total.get("types"), ensure_ascii=False))
    check(c, "난이도 분포 60/90/90/45/15", total.get("levels") == [60, 90, 90, 45, 15], total.get("levels"))
    check(c, "Java 단원 24개·강의 90~120개", st.get("java", {}).get("units") == 24 and 90 <= st.get("java", {}).get("lessons", 0) <= 120,
          f"단원 {st.get('java', {}).get('units')}, 강의 {st.get('java', {}).get('lessons')}")
    check(c, "Rust 단원 20개·강의 80~100개", st.get("rust", {}).get("units") == 20 and 80 <= st.get("rust", {}).get("lessons", 0) <= 100,
          f"단원 {st.get('rust', {}).get('units')}, 강의 {st.get('rust', {}).get('lessons')}")
    check(c, "예제 계획 Java 150~200·Rust 120~180",
          150 <= st.get("java", {}).get("planned_examples", 0) <= 200 and 120 <= st.get("rust", {}).get("planned_examples", 0) <= 180,
          f"Java {st.get('java', {}).get('planned_examples')}, Rust {st.get('rust', {}).get('planned_examples')}")
    code, out = ctx.run("G02-curriculum_doc_sync", [str(PYTHON), "scripts/gen_curriculum_doc.py", "--check"])
    check(c, "docs/CURRICULUM.md가 계획 데이터와 일치 (생성 문서 최신)", code == 0, tail(out, 1))
    return c


def g_content_schema(ctx: Context) -> list[dict]:
    c: list[dict] = []
    for name in SCHEMAS:
        p = ROOT / "content" / "schemas" / f"{name}.schema.json"
        ok = p.is_file()
        if ok:
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                ok = False
        check(c, f"스키마: {name}.schema.json", ok)
    for rel in ("content/curriculum/program.yaml", "content/curriculum/java/units.yaml", "content/curriculum/rust/units.yaml",
                "content/curriculum/java/exercise-plan.yaml", "content/curriculum/rust/exercise-plan.yaml",
                "content/units", "content/assessments", "platform/server/devacademy", "platform/web", "platform/runner/images",
                "scripts", "docs", "progress"):
        check(c, f"저장소 구조: {rel}", (ROOT / rel).exists())
    code, out = ctx.run("G03-validate_content", [str(PYTHON), "scripts/validate_content.py", "--json"])
    try:
        result = json.loads(out[out.index("{"):])
    except ValueError:
        check(c, "콘텐츠 정적 검증 실행", False, tail(out))
        return c
    ctx.cache["validate"] = result
    errs = result["errors"]
    check(c, "콘텐츠 정적 검증 오류 0건 (스키마, ID 중복, 선수 학습, 내부 링크, 필수 파일, 자리 표시자)",
          code == 0 and not errs, "; ".join(f"{e['path']}: {e['message']}" for e in errs[:5]) + (f" 외 {len(errs) - 5}건" if len(errs) > 5 else ""))
    # 검증기의 검증: 실제 콘텐츠 사본에 결함을 심어 정적 검증기와 계획 검증기가 잡아내는지 확인한다
    code, out = ctx.run("G03-pytest_validators", [str(PYTHON), "-m", "pytest", "tests/test_content_validate.py", "-q", "-p", "no:cacheprovider"],
                        cwd=SERVER, timeout=1800)
    m = re.search(r"(\d+) passed", out)
    check(c, "검증기가 심어 둔 결함을 잡아낸다 (스키마 위반, 깨진 링크, 순환, 계획 불일치, 자리 표시자, 민감 정보 등)",
          code == 0 and m is not None and int(m.group(1)) >= 30 and not re.search(r"\d+ (failed|error)", out), tail(out, 1))
    check(c, "학습자 데이터와 콘텐츠 분리 (.gitignore에 /data/)", "/data/" in (ROOT / ".gitignore").read_text(encoding="utf-8"))
    tracked = subprocess.run(["git", "ls-files", "data"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check(c, "학습자 데이터가 저장소에 추적되지 않음", not tracked, tracked[:200])
    return c


def g_grader(ctx: Context) -> list[dict]:
    c: list[dict] = []
    code, out = ctx.run("G04-runner_health", [str(PYTHON), "-m", "devacademy.runner.cli", "--runner", ctx.runner, "health"], cwd=SERVER, timeout=120)
    try:
        health = json.loads(out[out.index("{"):])
    except ValueError:
        health = {}
    check(c, f"실행 환경 준비 ({ctx.runner})", code == 0 and health.get("available"), tail(out, 3))
    if ctx.runner == "docker":
        check(c, "격리 실행 환경 사용 (Docker 샌드박스)", health.get("isolated") is True and all(health.get("images", {}).values()),
              json.dumps(health.get("images", {})))
    else:
        check(c, "격리 실행 환경 사용 (Docker 샌드박스)", False, "local-unsafe 방식으로는 Milestone 1을 판정할 수 없다")
    code, out = ctx.run("G04-pytest_runner", [str(PYTHON), "-m", "pytest", "tests/test_runner_core.py", "tests/test_runner_security.py",
                                              "-q", "-p", "no:cacheprovider", "-rs"], cwd=SERVER, timeout=2400,
                        env={"DEVACADEMY_RUNNER": ctx.runner})
    summary = tail(out, 1)
    m = re.search(r"(\d+) passed", out)
    passed = int(m.group(1)) if m else 0
    skipped = int(re.search(r"(\d+) skipped", out).group(1)) if re.search(r"(\d+) skipped", out) else 0
    failed = bool(re.search(r"\d+ (failed|error)", out))
    check(c, "채점기 테스트 통과 (Java·Rust × stdio·unit_test·test_quality, quiz, 컴파일 오류 판정)", code == 0 and not failed and passed >= 30, summary)
    check(c, "샌드박스 보안 테스트가 건너뛰어지지 않음 (네트워크 차단, 비특권, 읽기 전용, 시간·출력·메모리·프로세스 제한, 정리)",
          code == 0 and skipped == 0, f"skipped={skipped}")
    for rel in ("platform/runner/images/java/Dockerfile", "platform/runner/images/rust/Dockerfile", "platform/runner/images/limited-run",
                "platform/runner/lib/versions.json"):
        check(c, f"채점 환경 정의: {rel}", (ROOT / rel).is_file())
    return c


def representative_gate(track: str):
    def gate(ctx: Context) -> list[dict]:
        c: list[dict] = []
        unit = REPRESENTATIVE[track]
        sys.path.insert(0, str(SERVER))
        from devacademy.content.repository import ContentRepository
        repo = ContentRepository(ROOT / "content")
        plan = repo.unit_plans.get(unit, {})
        if not check(c, f"{unit} 단원 매니페스트", unit in repo.units, "unit.yaml 없음"):
            return c
        lessons = repo.unit_lessons(unit)
        exercises = repo.unit_exercises(unit)
        check(c, f"강의 {len(plan.get('lessons', []))}개 모두 제작", len(lessons) == len(plan.get("lessons", [])), f"{len(lessons)}개")
        check(c, f"정규 실습 문제 {plan.get('exercise_count')}개 모두 제작", len(exercises) == plan.get("exercise_count"), f"{len(exercises)}개")
        types: dict[str, int] = {}
        levels = [0] * 5
        for e in exercises:
            types[e.meta["type"]] = types.get(e.meta["type"], 0) + 1
            levels[e.meta["level"] - 1] += 1
        want_types = {k: v for k, v in plan.get("allocation", {}).get("types", {}).items() if v}
        check(c, "문제 유형 배분이 계획과 일치", types == want_types, json.dumps(types, ensure_ascii=False))
        check(c, "문제 난이도 배분이 계획과 일치", levels == plan.get("allocation", {}).get("levels"), levels)
        modes = {e.mode for e in exercises}
        check(c, "채점 방식 4종(stdio, unit_test, test_quality, quiz)이 모두 쓰임", {"stdio", "unit_test", "test_quality", "quiz"} <= modes, sorted(modes))
        examples = [x for l in lessons for x in l.examples.values()]
        runnable = sum(1 for x in examples if x.meta.get("kind") == "runnable")
        errors = sum(1 for x in examples if x.meta.get("kind") in ("compile_error", "runtime_error"))
        check(c, f"실행 가능한 예제 {plan.get('planned_examples')}개 이상", runnable >= plan.get("planned_examples", 0), f"{runnable}개")
        check(c, "의도적 오류 예제가 강의마다 1개 이상", errors >= len(lessons), f"{errors}개")
        check(c, "모든 강의에 도식(Mermaid) 포함", all("```mermaid" in l.body for l in lessons),
              [l.id for l in lessons if "```mermaid" not in l.body])
        check(c, "단원 사전 진단·학습 후 평가 제작", f"{unit}-PRE" in repo.assessments and f"{unit}-POST" in repo.assessments)
        static = ctx.cache.get("validate")
        if static is None:
            code, out = ctx.run(f"{track}-validate_unit", [str(PYTHON), "scripts/validate_content.py", "--unit", unit, "--json"])
            try:
                static = json.loads(out[out.index("{"):])
            except ValueError:
                static = {"errors": [{"path": "", "message": tail(out)}]}
        mine = [e for e in static["errors"] if f"/{unit}/" in e["path"] or e["path"].endswith(unit)]
        check(c, f"{unit} 정적 검증 오류 0건", not mine, "; ".join(f"{e['path']}: {e['message']}" for e in mine[:4]))
        # 실제 실행 검증: 모범 답안, 시작 코드, 변이, 예제
        gid = "G05" if track == "java" else "G06"
        code, out = ctx.run(f"{gid}-runner_unit_{unit}", [str(PYTHON), "-m", "devacademy.runner.cli", "--runner", ctx.runner, "--jobs", "3",
                                                         "--json", "unit", unit], cwd=SERVER, timeout=3600)
        try:
            report = json.loads(out[out.index("{"):])
        except ValueError:
            check(c, "단원 실행 검증", False, tail(out))
            return c
        bad_ex = [r for r in report["exercises"] if not r["ok"]]
        bad_xm = [r for r in report["examples"] if not r["ok"]]
        detail = "; ".join(f"{r['id']}: " + ", ".join(k["check"] for k in r["checks"] if not k["ok"]) for r in bad_ex[:4])
        check(c, f"모든 문제의 모범 답안이 실제 채점 환경에서 전체 테스트 통과 ({len(report['exercises'])}개)",
              not any(k["check"].startswith("solution") and not k["ok"] for r in report["exercises"] for k in r["checks"]), detail)
        check(c, "모든 시작 코드가 선언한 상태(미완성·결함·컴파일 오류)와 일치",
              not any(k["check"].startswith("starter") and not k["ok"] for r in report["exercises"] for k in r["checks"]), detail)
        mutant_checks = [k for r in report["exercises"] for k in r["checks"] if k["check"].startswith("mutant.") or k["check"] == "solution.kills_all_mutants"]
        check(c, f"모든 변이(대표 오답) 구현이 테스트에 검출됨 ({len(mutant_checks)}건)",
              bool(mutant_checks) and all(k["ok"] for k in mutant_checks), detail)
        check(c, "문제 실행 검증 전체 통과", not bad_ex and len(report["exercises"]) == plan.get("exercise_count"), detail)
        check(c, f"모든 예제가 선언대로 컴파일·실행됨 ({len(report['examples'])}개)", not bad_xm and len(report["examples"]) == len(examples),
              "; ".join(f"{r['id']}: {r.get('problems')}" for r in bad_xm[:4]))
        ctx.cache[f"unit_{unit}"] = {"exercises": len(report["exercises"]), "examples": len(report["examples"]), "mutants": len(mutant_checks)}
        return c
    return gate


def g_backend(ctx: Context) -> list[dict]:
    c: list[dict] = []
    for rel in ("platform/server/devacademy/api", "platform/server/devacademy/store", "platform/server/requirements.txt", "scripts/backup.py"):
        check(c, f"구성 요소: {rel}", (ROOT / rel).exists())
    req = ROOT / "platform" / "server" / "requirements.txt"
    if req.is_file():
        lines = [ln.strip() for ln in req.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
        loose = [ln for ln in lines if "==" not in ln]
        check(c, "Python 의존성 버전 고정 (==)", lines and not loose, loose[:5])
    tests = sorted(p.name for p in (SERVER / "tests").glob("test_api_*.py")) + sorted(p.name for p in (SERVER / "tests").glob("test_store_*.py"))
    if not check(c, "백엔드 테스트 파일 존재", len(tests) >= 2, tests):
        return c
    code, out = ctx.run("G07-pytest_backend", [str(PYTHON), "-m", "pytest", *[f"tests/{t}" for t in tests], "-q", "-p", "no:cacheprovider", "-rs"],
                        cwd=SERVER, timeout=2400, env={"DEVACADEMY_RUNNER": ctx.runner})
    m = re.search(r"(\d+) passed", out)
    passed = int(m.group(1)) if m else 0
    failed = bool(re.search(r"\d+ (failed|error)", out))
    check(c, "API·저장소 테스트 통과", code == 0 and not failed and passed >= 25, tail(out, 1))
    return c


def g_frontend(ctx: Context) -> list[dict]:
    c: list[dict] = []
    pkg_path = WEB / "package.json"
    if not check(c, "platform/web/package.json", pkg_path.is_file()):
        return c
    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    loose = [f"{k}@{v}" for k, v in deps.items() if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[\w.]+)?", v)]
    check(c, "npm 의존성 버전 고정 (범위 지정자 없음)", deps and not loose, loose[:6])
    check(c, "package-lock.json 존재", (WEB / "package-lock.json").is_file())
    for dep in ("next", "react", "typescript", "tailwindcss", "@monaco-editor/react", "mermaid", "katex"):
        check(c, f"기술 스택: {dep}", dep in deps, deps.get(dep, "없음"))
    if not (WEB / "node_modules").is_dir():
        code, out = ctx.run("G08-npm_ci", [NPM, "ci"], cwd=WEB, timeout=1800)
        check(c, "npm ci", code == 0, tail(out, 3))
    for name, argv, timeout in (("typecheck", [NPM, "run", "typecheck"], 900), ("lint", [NPM, "run", "lint"], 900),
                                ("unit_test", [NPM, "test"], 900), ("build", [NPM, "run", "build"], 1800)):
        code, out = ctx.run(f"G08-{name}", argv, cwd=WEB, timeout=timeout)
        check(c, f"npm {name}", code == 0, tail(out, 3))
    # 런타임 외부 네트워크 의존 금지 (정적 확인). 실제 요청이 0건인지는 G11의 브라우저 E2E가 모든 테스트에서 단언한다.
    def scan(bases: list[Path], needles: tuple[str, ...]) -> list[str]:
        found: list[str] = []
        for base in bases:
            if not base.is_dir():
                continue
            for p in base.rglob("*"):
                if p.is_file() and p.suffix in {".ts", ".tsx", ".js", ".mjs", ".css", ".html"} and p.stat().st_size < 30 * 1024 * 1024:
                    text = p.read_text(encoding="utf-8", errors="ignore")
                    found += [f"{p.relative_to(WEB).as_posix()}: {n}" for n in needles if n in text]
        return found

    cdn = ("cdn.jsdelivr.net", "unpkg.com", "cdnjs.cloudflare.com")
    fonts_analytics = ("fonts.googleapis.com", "fonts.gstatic.com", "googletagmanager.com", "google-analytics.com")
    # (1) 직접 작성한 소스에는 외부 CDN·글꼴·분석 도구 주소가 전혀 없어야 한다
    hits = scan([WEB / "src"], cdn + fonts_analytics)
    check(c, "작성한 소스(src/)에 외부 CDN·글꼴·분석 도구 주소 없음", not hits, hits[:5])
    # (2) 빌드 산출물에 외부 글꼴·분석 도구 주소가 없어야 한다
    hits = scan([WEB / ".next" / "static", WEB / ".next" / "server" / "app"], fonts_analytics)
    check(c, "빌드 산출물에 외부 글꼴·분석 도구 주소 없음", not hits, hits[:5])
    # (3) Monaco 편집기는 로컬 자산으로 불러오도록 설정되어 있어야 한다.
    #     (번들에 포함된 @monaco-editor/loader의 기본 CDN 주소 문자열은 이 설정으로 덮어쓰이며, 실제 요청 여부는 G11이 확인한다)
    src_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in (WEB / "src").rglob("*.tsx")) if (WEB / "src").is_dir() else ""
    local_loader = re.search(r"loader\.config\(\s*\{\s*paths:\s*\{\s*vs:\s*[\"']/monaco/vs[\"']", src_text) is not None
    check(c, "Monaco 편집기를 로컬 자산(/monaco/vs)에서 불러오도록 설정", local_loader and (WEB / "public" / "monaco" / "vs" / "loader.js").is_file(),
          f"loader.config 설정={local_loader}, public/monaco/vs/loader.js 존재={(WEB / 'public' / 'monaco' / 'vs' / 'loader.js').is_file()}")
    return c


def _integration(ctx: Context) -> dict:
    if "integration" in ctx.cache:
        return ctx.cache["integration"]
    out_json = ctx.run_dir / "integration.json"
    code, out = ctx.run("G09-integration_test", [str(PYTHON), "scripts/integration_test.py", "--runner", ctx.runner, "--json", str(out_json)], timeout=3600)
    report = {"ok": False, "features": {}, "steps": [], "fatal": tail(out, 3)}
    if out_json.is_file():
        try:
            report = json.loads(out_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    report["exit_code"] = code
    ctx.cache["integration"] = report
    return report


def g_integration(ctx: Context) -> list[dict]:
    c: list[dict] = []
    rep = _integration(ctx)
    check(c, "통합 테스트 실행 (실제 API 서버 프로세스 + 실제 콘텐츠 + Docker 채점)", rep.get("fatal") is None and rep.get("steps"), rep.get("fatal"))
    check(c, "통합 테스트가 격리 채점 환경에서 실행됨", rep.get("runner") == "docker", rep.get("runner"))
    for fid in P0_FEATURES:
        if fid == "P0-9":
            continue  # 백업·복원은 G10에서 판정
        f = rep.get("features", {}).get(fid, {})
        failing = [s["name"] + ": " + s["detail"][:200] for s in rep.get("steps", []) if s["feature"] == fid and not s["ok"]]
        check(c, f"{fid} {f.get('title', '')} ({f.get('passed', 0)}/{f.get('steps', 0)} 단계)", f.get("ok") is True, "; ".join(failing[:3]))
    flow = [s for s in rep.get("steps", []) if "모범 답안이 API 제출에서 통과" in s["name"]]
    authored = sorted(p.parent.name for p in (ROOT / "content" / "units").glob("*/*/unit.yaml"))
    covered = sorted(s["name"].split()[0] for s in flow)
    check(c, f"제작된 단원 {len(authored)}개(대표 단원 J04·R04 포함)의 모든 문제를 API로 제출해 채점 통과",
          covered == authored and set(REPRESENTATIVE.values()) <= set(covered) and all(s["ok"] for s in flow),
          f"제출 확인된 단원 {covered}; " + "; ".join(s["detail"][:200] for s in flow if not s["ok"]))
    return c


def g_backup(ctx: Context) -> list[dict]:
    c: list[dict] = []
    rep = _integration(ctx)
    steps = [s for s in rep.get("steps", []) if s["feature"] == "P0-9"]
    check(c, "백업·복원 검증 단계가 실행됨", len(steps) >= 4, f"{len(steps)}단계")
    for s in steps:
        check(c, s["name"], s["ok"], s["detail"])
    persisted = [s for s in rep.get("steps", []) if s["feature"] in ("P0-3", "P0-7") and s["ok"]]
    check(c, "학습 데이터 저장 (초안, 진도, 제출, 메모가 저장되고 재조회됨)", len(persisted) >= 3, f"{len(persisted)}단계 통과")
    return c


def g_e2e(ctx: Context) -> list[dict]:
    c: list[dict] = []
    specs = sorted((WEB / "e2e").glob("*.spec.ts")) if (WEB / "e2e").is_dir() else []
    if not check(c, "브라우저 E2E 테스트 존재 (platform/web/e2e)", bool(specs), "e2e 테스트 파일 없음"):
        return c
    result_json = ctx.run_dir / "e2e-results.json"
    code, out = ctx.run("G11-playwright", [NPX, "playwright", "test", "--reporter=line,json"], cwd=WEB, timeout=3600,
                        env={"PLAYWRIGHT_JSON_OUTPUT_NAME": str(result_json), "DEVACADEMY_RUNNER": ctx.runner})
    stats = {}
    titles: list[tuple[str, str]] = []
    if result_json.is_file():
        try:
            data = json.loads(result_json.read_text(encoding="utf-8"))
            stats = data.get("stats", {})

            def walk(suite: dict) -> None:
                for spec in suite.get("specs", []):
                    status = "passed" if spec.get("ok") else "failed"
                    titles.append((spec.get("title", ""), status))
                for child in suite.get("suites", []):
                    walk(child)
            for s in data.get("suites", []):
                walk(s)
        except json.JSONDecodeError:
            pass
    expected = stats.get("expected", 0)
    bad = stats.get("unexpected", 0) + stats.get("flaky", 0)
    skipped = stats.get("skipped", 0)
    check(c, "브라우저 E2E 통과 (실제 브라우저 + 실제 서버 + 실제 콘텐츠)", code == 0 and expected >= 6 and bad == 0,
          f"통과 {expected}, 실패·불안정 {bad}, 건너뜀 {skipped} / {tail(out, 2)}")
    check(c, "건너뛴 E2E 테스트 없음", skipped == 0 and bool(titles), f"skipped={skipped}")
    # 런타임 외부 네트워크 의존 금지: 모든 E2E 테스트가 "외부 도메인 요청 0건"을 자동으로 단언하는 공용 픽스처를 써야 한다
    fixtures = (WEB / "e2e" / "fixtures.ts").read_text(encoding="utf-8") if (WEB / "e2e" / "fixtures.ts").is_file() else ""
    enforces = "auto: true" in fixtures and "외부 도메인 요청" in fixtures and "toEqual([])" in fixtures
    bypass = [p.name for p in specs if not re.search(r"import\s*\{[^}]*\btest\b[^}]*\}\s*from\s*[\"']\./fixtures[\"']", p.read_text(encoding="utf-8"))]
    check(c, "모든 E2E 테스트가 브라우저의 외부 도메인 요청 0건을 단언한다 (오프라인 동작)", enforces and not bypass,
          f"픽스처 단언={enforces}, 공용 픽스처를 쓰지 않는 파일={bypass}")
    joined = " | ".join(t for t, st in titles if st == "passed")
    for label, words in (("교육과정 탐색", ["교육과정"]), ("교재 열람", ["교재", "강의"]), ("검색", ["검색"]),
                         ("코드 제출·채점 (Java)", ["Java"]), ("코드 제출·채점 (Rust)", ["Rust"]), ("퀴즈", ["퀴즈"]),
                         ("진단 평가·시작점 추천", ["진단"]), ("백업·복원", ["백업"])):
        check(c, f"E2E 시나리오: {label}", any(w in joined for w in words), "해당 시나리오의 통과한 테스트가 없다")
    return c


def g_hygiene(ctx: Context) -> list[dict]:
    c: list[dict] = []
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, capture_output=True, text=True)
    top = Path(p.stdout.strip()) if p.returncode == 0 and p.stdout.strip() else None
    check(c, "프로젝트 전용 Git 저장소", top is not None and top.resolve() == ROOT.resolve(), top)
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    commits = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    check(c, "Git 체크포인트 (커밋 5개 이상)", commits.isdigit() and int(commits) >= 5, f"{commits}개")
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.strip().splitlines()
    dirty = [d for d in dirty if not d[3:].startswith("progress/")]
    check(c, "작업 트리의 변경 사항이 모두 커밋됨 (progress/ 제외)", not dirty, dirty[:6])
    hits: list[str] = []
    for rel in files:
        path = ROOT / rel
        if not path.is_file() or path.suffix.lower() in {".jar", ".png", ".ico", ".woff", ".woff2", ".lock"} or rel.endswith("package-lock.json"):
            continue
        if path.stat().st_size > 1024 * 1024:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        # 한 줄이 매우 긴 파일(축소된 스크립트 등)에서 정규식이 느려지지 않도록 줄 단위로, 2,000자 이하의 줄만 검사한다
        lines = [ln for ln in text.splitlines() if len(ln) <= 2000]
        for pattern, label in SECRET_PATTERNS:
            needs_at = label == "이메일 주소"
            for line_no, ln in enumerate(lines, 1):
                if needs_at and "@" not in ln:
                    continue
                m = pattern.search(ln)
                if m:
                    # 검출한 값은 보고서에 옮겨 적지 않는다 (증거 파일이 그 값을 다시 퍼뜨리지 않도록 위치와 종류만 남긴다)
                    hits.append(f"{rel}:{line_no}: {label} (길이 {len(m.group(0))}자, 값은 가림)")
                    break
    check(c, "개인정보·자격증명으로 보이는 문자열 없음 (추적 파일 전체)", not hits, hits[:6])
    forbidden = [f for f in files if f.startswith("data/") or f.endswith(".env") or "/.env." in f or f.endswith(".db") or f.endswith(".sqlite")]
    check(c, "학습자 데이터·환경 파일·DB 파일이 추적되지 않음", not forbidden, forbidden[:5])
    empties = [f for f in files if (ROOT / f).is_file() and (ROOT / f).stat().st_size == 0 and not f.endswith("__init__.py") and not f.endswith(".gitkeep")]
    check(c, "빈 파일 없음", not empties, empties[:6])
    versions = ROOT / "platform" / "runner" / "lib" / "versions.json"
    ok = False
    if versions.is_file():
        v = json.loads(versions.read_text(encoding="utf-8"))
        ok = all("sha256" in item and "version" in item and "license" in item for item in v.values())
    check(c, "채점기 외부 의존성의 버전·체크섬·라이선스 기록", ok)
    arch = (ROOT / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8") if (ROOT / "docs" / "ARCHITECTURE.md").is_file() else ""
    check(c, "의존성 라이선스 표 (docs/ARCHITECTURE.md)", "라이선스" in arch and "MIT" in arch and "Apache" in arch)
    return c


GATES = [
    Gate("G01", "specs", "전체 제작 명세 문서와 작업 상태 파일", g_specs),
    Gate("G02", "curriculum_plan", "전체 교육과정 명세와 300문제 제작 계획", g_curriculum_plan),
    Gate("G03", "content_schema", "저장소 구조와 콘텐츠 스키마", g_content_schema),
    Gate("G04", "grader", "Java·Rust 채점기와 격리 실행 환경", g_grader),
    Gate("G05", "representative_java", "Java 대표 단원 J04 완성", representative_gate("java")),
    Gate("G06", "representative_rust", "Rust 대표 단원 R04 완성", representative_gate("rust")),
    Gate("G07", "backend", "API 서버와 학습자 데이터 저장소", g_backend),
    Gate("G08", "frontend", "웹 프런트엔드 빌드와 테스트", g_frontend),
    Gate("G09", "integration", "교재 열람부터 제출·채점까지 통합 테스트 (P0 기능)", g_integration),
    Gate("G10", "backup_restore", "학습 데이터 저장 및 백업·복원", g_backup),
    Gate("G11", "e2e_browser", "실제 브라우저 주요 사용자 흐름", g_e2e),
    Gate("G12", "hygiene", "저장소 위생 (민감 정보, 커밋, 버전 고정, 라이선스)", g_hygiene),
]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Milestone 1 완료 판정")
    ap.add_argument("--only", help="쉼표로 구분한 게이트 ID 또는 키 (예: G02,G03). 지정하면 전체 판정은 미완료로 기록된다")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--runner", choices=["docker", "local-unsafe"], default="docker",
                    help="채점 실행 방식. local-unsafe로는 Milestone 1을 완료로 판정하지 않는다")
    args = ap.parse_args()
    if args.list:
        for g in GATES:
            print(f"{g.id} {g.key:20s} {g.title}")
        return 0
    selected = GATES
    if args.only:
        wanted = {w.strip() for w in args.only.split(",") if w.strip()}
        selected = [g for g in GATES if g.id in wanted or g.key in wanted]
        unknown = wanted - {g.id for g in GATES} - {g.key for g in GATES}
        if unknown or not selected:
            print(f"알 수 없는 게이트: {sorted(unknown)}", file=sys.stderr)
            return 2
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = ROOT / "progress" / "verification" / stamp
    ctx = Context(run_dir, args.runner)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"Milestone 1 검증 시작: {stamp} (commit {head[:10] or '없음'}, runner={args.runner})\n", flush=True)
    results = []
    started_all = time.monotonic()
    for g in GATES:
        if g not in selected:
            results.append({"id": g.id, "key": g.key, "title": g.title, "status": "not_run", "checks": [], "duration_s": 0})
            continue
        print(f"▶ {g.id} {g.title}", flush=True)
        started = time.monotonic()
        try:
            checks = g.fn(ctx)
        except Exception as e:  # 게이트 자체의 오류도 실패로 기록한다
            import traceback
            checks = [{"check": "게이트 실행", "ok": False, "detail": f"{type(e).__name__}: {e}"}]
            (ctx.logs / f"{g.id}-exception.log").write_text(traceback.format_exc(), encoding="utf-8")
        ok = bool(checks) and all(k["ok"] for k in checks)
        dur = round(time.monotonic() - started, 1)
        results.append({"id": g.id, "key": g.key, "title": g.title, "status": "passed" if ok else "failed", "checks": checks, "duration_s": dur})
        for k in checks:
            if not k["ok"]:
                print(f"    FAIL {k['check']} :: {k['detail']}", flush=True)
        print(f"  {'PASS' if ok else 'FAIL'} ({sum(k['ok'] for k in checks)}/{len(checks)} 항목, {dur}초)\n", flush=True)
    passed = [r for r in results if r["status"] == "passed"]
    failed = [r for r in results if r["status"] == "failed"]
    not_run = [r for r in results if r["status"] == "not_run"]
    complete = len(passed) == len(GATES)
    report = {
        "milestone": 1,
        "complete": complete,
        "verdict": "완료" if complete else "미완료",
        "timestamp": stamp, "commit": head, "runner": args.runner,
        "duration_s": round(time.monotonic() - started_all, 1),
        "summary": {"gates": len(GATES), "passed": len(passed), "failed": len(failed), "not_run": len(not_run),
                    "checks": sum(len(r["checks"]) for r in results), "checks_passed": sum(k["ok"] for r in results for k in r["checks"])},
        "representative_units": {k: v for k, v in ctx.cache.items() if k.startswith("unit_")},
        "gates": results,
        "logs": f"progress/verification/{stamp}/logs",
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not args.only:
        shutil.copy(run_dir / "report.json", ROOT / "progress" / "milestone1.json")
    print("=" * 72)
    for r in results:
        mark = {"passed": "PASS", "failed": "FAIL", "not_run": "----"}[r["status"]]
        print(f"{mark}  {r['id']} {r['title']} ({sum(k['ok'] for k in r['checks'])}/{len(r['checks'])})")
    print("=" * 72)
    print(f"Milestone 1: {report['verdict']} — 게이트 {len(passed)}/{len(GATES)} 통과"
          + (f", 실행하지 않음 {len(not_run)}" if not_run else "") + f", 점검 항목 {report['summary']['checks_passed']}/{report['summary']['checks']}")
    print(f"증거: progress/verification/{stamp}/report.json")
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main())
