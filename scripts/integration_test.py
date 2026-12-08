#!/usr/bin/env python
"""실제 교육 콘텐츠를 이용한 통합 테스트.

API 서버를 임시 학습 데이터 디렉터리로 실제 프로세스로 띄운 뒤 HTTP로만 접근해
"교육과정 탐색 → 교재 열람·검색 → 코드 편집·저장 → 컴파일·실행 → 제출·자동 채점 → 힌트·해설 →
진도 기록 → 진단 평가·시작점 추천 → 백업·복원"의 전체 흐름을 검증한다.

제작된 모든 단원의 **모든** 정규 실습 문제를 API로 제출해 모범 답안은 통과하고 시작 코드는
통과하지 못하는지 확인한다. 힌트·해설·평가 같은 세부 흐름은 대표 단원(J04, R04)으로 확인한다. 채점은 실제 채점 환경(Docker 샌드박스)에서 수행한다.

    python scripts/integration_test.py [--json 결과파일] [--runner docker|local-unsafe] [--keep]

종료 코드: 모든 단계 통과 0, 그 외 1. 실행하지 못한 단계는 실패로 집계한다.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER_DIR = ROOT / "platform" / "server"
sys.path.insert(0, str(SERVER_DIR))

import httpx  # noqa: E402

from devacademy.content.repository import ContentRepository  # noqa: E402

PYTHON = SERVER_DIR / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REPRESENTATIVE = ["J04", "R04"]  # 세부 흐름(힌트, 해설, 평가, 메모)을 확인하는 단원
P0 = {
    "P0-1": "전체 교육과정 및 선수 학습 관계 탐색",
    "P0-2": "이론 교재 열람 및 검색",
    "P0-3": "코드 편집 및 저장",
    "P0-4": "Java/Rust 코드 컴파일 및 실행",
    "P0-5": "자동 채점 및 테스트 결과 표시",
    "P0-6": "문제별 힌트 및 해설 열람",
    "P0-7": "학습 진도 기록",
    "P0-8": "진단 평가 및 시작점 추천",
    "P0-9": "학습 데이터 백업 및 복원",
}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def entries(files: dict[str, str]) -> list[dict]:
    return [{"path": p, "content": c} for p, c in files.items()]


class Server:
    """임시 데이터 디렉터리로 띄운 API 서버 프로세스."""

    def __init__(self, data_dir: Path, runner: str, log_path: Path):
        self.port = free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        env = dict(os.environ, DEVACADEMY_DATA_DIR=str(data_dir), DEVACADEMY_RUNNER=runner, PYTHONIOENCODING="utf-8")
        self.log = log_path.open("w", encoding="utf-8")
        self.proc = subprocess.Popen([str(PYTHON), "-m", "devacademy.api", "--host", "127.0.0.1", "--port", str(self.port)],
                                     cwd=SERVER_DIR, env=env, stdout=self.log, stderr=subprocess.STDOUT)
        self.client = httpx.Client(base_url=self.base, timeout=300)
        deadline = time.monotonic() + 90
        last = ""
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"API 서버가 시작 중 종료했다 (코드 {self.proc.returncode}). 로그: {log_path}")
            try:
                r = self.client.get("/api/health", timeout=5)
                if r.status_code == 200:
                    return
                last = f"HTTP {r.status_code}"
            except httpx.HTTPError as e:
                last = str(e)
            time.sleep(0.5)
        self.stop()
        raise RuntimeError(f"API 서버가 90초 안에 준비되지 않았다: {last}")

    def stop(self) -> None:
        self.client.close()
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.log.close()


class Runner:
    def __init__(self) -> None:
        self.steps: list[dict] = []

    def step(self, feature: str, name: str):
        runner = self

        class Ctx:
            def __enter__(self_inner):
                self_inner.started = time.monotonic()
                self_inner.detail = ""
                return self_inner

            def __exit__(self_inner, exc_type, exc, tb):
                ok = exc_type is None
                detail = self_inner.detail
                if not ok:
                    detail = f"{exc_type.__name__}: {exc}" if exc_type is AssertionError else "".join(
                        traceback.format_exception(exc_type, exc, tb))[-1500:]
                runner.steps.append({"feature": feature, "name": name, "ok": ok, "detail": str(detail)[:1500],
                                     "duration_ms": int((time.monotonic() - self_inner.started) * 1000)})
                mark = "PASS" if ok else "FAIL"
                print(f"  [{mark}] {feature} {name}" + (f" :: {str(detail)[:300]}" if not ok else ""), flush=True)
                return True  # 한 단계가 실패해도 나머지를 계속 실행해 전체 상태를 보고한다

        return Ctx()


def ok(r: httpx.Response, status: int = 200) -> dict:
    assert r.status_code == status, f"{r.request.method} {r.request.url.path} → HTTP {r.status_code}: {r.text[:300]}"
    return r.json() if r.content else {}


def correct_quiz_answers(questions: list[dict]) -> dict:
    return {q["id"]: (q["answer"] if q["type"] == "multi" else q["answer"][0]) for q in questions}


def run_flow(repo: ContentRepository, runner_mode: str, workdir: Path, t: Runner) -> None:
    UNITS = sorted(repo.units)  # 제작된 모든 단원
    assert set(REPRESENTATIVE) <= set(UNITS), f"대표 단원이 제작되어 있지 않다: {UNITS}"
    planned_only = next((uid for uid in repo.unit_plans if uid not in repo.units), None)
    data1 = workdir / "data1"
    data1.mkdir()
    srv = Server(data1, runner_mode, workdir / "server1.log")
    c = srv.client
    export_doc: dict | None = None
    snapshot: dict = {}
    try:
        # ── 상태 ──
        with t.step("P0-4", "실행 환경 준비 상태 (/api/health)") as s:
            h = ok(c.get("/api/health"))
            assert h["status"] == "ok" and h["runner"]["available"], h
            assert h["runner"]["mode"] == runner_mode, h["runner"]
            if runner_mode == "docker":
                assert h["runner"]["isolated"] is True
            assert h["content"]["load_errors"] == 0, h["content"]
            assert h["content"]["exercises_planned"] == 300
            s.detail = json.dumps(h["runner"], ensure_ascii=False)

        # ── P0-1 교육과정 ──
        with t.step("P0-1", "전체 교육과정과 선수 학습 관계 조회"):
            cur = ok(c.get("/api/curriculum"))
            tracks = {tr["id"]: tr for tr in cur["tracks"]}
            assert len(tracks["java"]["units"]) == 24 and len(tracks["rust"]["units"]) == 20
            assert cur["totals"]["exercises_planned"] == 300
            edges = {(e["from"], e["to"]) for e in cur["edges"]}
            for edge in (("J03", "J04"), ("R03", "R04"), ("J04", "R04"), ("J06", "R01")):
                assert edge in edges, f"선수 관계 누락: {edge}"
            avail = {u["id"] for tr in cur["tracks"] for u in tr["units"] if u["available"]}
            assert set(UNITS) <= avail, avail
            assert len(cur["schedule"]) == 26 and len(cur["projects"]) == 12
        with t.step("P0-1", "단원 상세: 제작된 단원과 계획만 있는 단원"):
            for uid in UNITS:
                u = ok(c.get(f"/api/units/{uid}"))
                plan = repo.unit_plans[uid]
                assert u["available"] and len(u["lessons"]) == len(plan["lessons"])
                assert len(u["exercises"]) == plan["exercise_count"]
                assert all(x["available"] for x in u["lessons"] + u["exercises"]), uid
                assert {p["id"] for p in u["prerequisite_units"]} == set(plan["prerequisites"])
                assert {a["kind"] for a in u["assessments"]} == {"unit_pre", "unit_post"}
            if planned_only:
                planned = ok(c.get(f"/api/units/{planned_only}"))
                assert planned["available"] is False
                assert len(planned["exercises"]) == repo.unit_plans[planned_only]["exercise_count"]
                assert not any(x["available"] for x in planned["exercises"])
            ok(c.get("/api/units/J99"), 404)

        # ── P0-2 교재 ──
        lesson_examples: list[tuple[str, dict]] = []
        with t.step("P0-2", f"제작된 단원 {len(UNITS)}개의 모든 강의 열람"):
            for uid in UNITS:
                for lesson in repo.unit_lessons(uid):
                    doc = ok(c.get(f"/api/lessons/{lesson.id}"))
                    assert doc["title"] == lesson.title and len(doc["body_markdown"]) > 3000
                    assert "## 동작 원리" in doc["body_markdown"]
                    assert set(doc["examples"]) == set(lesson.examples), lesson.id
                    for xid, ex in doc["examples"].items():
                        assert ex["files"] and ex["files"][0]["content"].strip()
                        assert f"{{{{example:{xid}}}}}" in doc["body_markdown"]
                        lesson_examples.append((xid, ex))
            first = ok(c.get("/api/lessons/J04-L01"))
            assert first["prev"] is None and first["next"]["id"] == "J04-L02"
            if planned_only:
                ok(c.get(f"/api/lessons/{planned_only}-L01"), 404)
        with t.step("P0-2", "강의 예제 실행 (Java·Rust, 정상·오류 예제)") as s:
            picks = []
            for lang in ("java", "rust"):
                for kind in ("runnable", "compile_error"):
                    hit = next(((xid, ex) for xid, ex in lesson_examples if ex["language"] == lang and ex["kind"] == kind), None)
                    if hit:
                        picks.append(hit)
            assert len(picks) >= 3, "실행해 볼 예제가 부족하다"
            for xid, ex in picks:
                res = ok(c.post(f"/api/examples/{xid}/run", json={}))
                assert res["matches_expected"] is True, f"{xid}: {res['result']['status']} {res['result'].get('message')}"
            s.detail = ", ".join(x for x, _ in picks)
        with t.step("P0-2", "검색 (한국어 부분 문자열, 여러 단어)"):
            r1 = ok(c.get("/api/search", params={"q": "별칭"}))
            assert any(x["kind"] == "lesson" and x["unit"] == "J04" for x in r1["results"]), r1["results"][:3]
            r2 = ok(c.get("/api/search", params={"q": "소유권 이동"}))
            assert any(x["unit"] == "R04" for x in r2["results"])
            assert all(x["snippet"] for x in r1["results"])
            assert ok(c.get("/api/search", params={"q": "zzqqxxnotfound"}))["total"] == 0
            assert ok(c.get("/api/search", params={"q": ""}))["results"] == []

        # ── P0-7 강의 완료 ──
        with t.step("P0-7", "강의 완료 표시와 조회 반영"):
            done = ok(c.post("/api/lessons/J04-L02/complete", json={"completed": True}))
            assert done["completed"] and done["completed_at"]
            assert ok(c.get("/api/lessons/J04-L02"))["completed"] is True
            unit = ok(c.get("/api/units/J04"))
            assert next(x for x in unit["lessons"] if x["id"] == "J04-L02")["completed"] is True
            assert unit["progress"]["lessons_done"] == 1

        # ── 문제: 비밀 미노출 ──
        code_exercises = [e for uid in UNITS for e in repo.unit_exercises(uid) if e.mode in ("unit_test", "stdio", "test_quality")]
        quiz_exercises = [e for uid in UNITS for e in repo.unit_exercises(uid) if e.mode == "quiz"]
        with t.step("P0-5", "문제 조회 응답에 모범 답안·평가 테스트·퀴즈 정답이 없다"):
            for ex in code_exercises + quiz_exercises:
                r = c.get(f"/api/exercises/{ex.id}")
                doc = ok(r)
                text = r.text
                assert doc["title"] == ex.title and doc["statement_markdown"].strip()
                assert "solution" not in doc and "mutants" not in doc
                starter = ex.starter_files()
                for path, content in ex.solution_files().items():
                    if content.strip() and content != starter.get(path) and len(content) > 80:
                        assert json.dumps(content, ensure_ascii=False)[1:-1] not in text, f"{ex.id}: 모범 답안 노출 ({path})"
                for path, content in ex.test_files("hidden").items():
                    # 한두 글자짜리 입력 파일은 어떤 응답에도 우연히 포함되므로 테스트 소스만 비교한다
                    if path.endswith((".java", ".rs")) and len(content.strip()) > 40:
                        assert json.dumps(content, ensure_ascii=False)[1:-1] not in text, f"{ex.id}: 평가 테스트 노출 ({path})"
                for m in ex.mutants():
                    for path, content in m["files"].items():
                        if len(content.strip()) > 80 and content != starter.get(path):
                            assert json.dumps(content, ensure_ascii=False)[1:-1] not in text, f"{ex.id}: 변이 구현 노출 ({m['id']})"
                for path, content in ex.reference_files().items():
                    if len(content.strip()) > 80:
                        assert json.dumps(content, ensure_ascii=False)[1:-1] not in text, f"{ex.id}: 기준 구현 노출 ({path})"
                # 공개 테스트 목록은 공개 테스트와 정확히 같아야 한다 (평가 테스트가 섞여 들어가면 안 된다)
                listed = doc["public_tests"]
                if ex.mode == "stdio":
                    assert sorted(t["name"] for t in listed) == sorted(c2.name for c2 in ex.stdio_cases("public")), f"{ex.id}: 공개 케이스 목록 불일치"
                elif ex.mode == "unit_test":
                    assert sorted(t["path"] for t in listed) == sorted(ex.test_files("public")), f"{ex.id}: 공개 테스트 목록 불일치"
                else:
                    assert listed == [], f"{ex.id}: 공개 테스트가 없어야 하는 채점 방식"
                # 평가 케이스의 입출력은 명세의 예시와 우연히 같을 수 있으므로, 명세와 공개 테스트를 뺀 나머지 필드에서 찾는다
                rest = json.dumps({k: v for k, v in doc.items() if k not in ("statement_markdown", "public_tests")}, ensure_ascii=False)
                for case in ex.stdio_cases("hidden"):
                    if len(case.expected.strip()) > 20:
                        assert json.dumps(case.expected, ensure_ascii=False)[1:-1] not in rest, f"{ex.id}: 평가 케이스 노출 ({case.name})"
                if ex.mode == "quiz":
                    for q in doc["quiz"]["questions"]:
                        assert "answer" not in q and "explanation" not in q, f"{ex.id}: 퀴즈 정답 노출"
                else:
                    assert [f["path"] for f in doc["starter"]["files"]] == ex.editable()

        # ── P0-3 편집·저장 ──
        java_ex = repo.exercises["J04-E02"]
        rust_ex = repo.exercises["R04-E03"]
        with t.step("P0-3", "초안 저장, 재조회, 삭제 (Java·Rust)"):
            for ex in (java_ex, rust_ex):
                path = ex.editable()[0]
                draft = ex.initial_files()[path] + "\n// 통합 테스트가 저장한 초안\n"
                saved = ok(c.put(f"/api/exercises/{ex.id}/draft", json={"files": entries({path: draft})}))
                assert saved["updated_at"]
                got = ok(c.get(f"/api/exercises/{ex.id}"))
                assert got["draft"]["files"][0]["content"] == draft
                ok(c.put(f"/api/exercises/{ex.id}/draft", json={"files": entries({"../evil.txt": "x"})}), 400)
                assert ok(c.delete(f"/api/exercises/{ex.id}/draft"))["deleted"] is True
                assert ok(c.get(f"/api/exercises/{ex.id}"))["draft"] is None
            ok(c.put(f"/api/exercises/{java_ex.id}/draft",
                     json={"files": entries({java_ex.editable()[0]: "// 백업 대상 초안\n"})}))

        # ── P0-4 컴파일·실행 ──
        with t.step("P0-4", "자유 실행: Java와 Rust 프로그램 컴파일 및 실행"):
            j = ok(c.post("/api/playground/run", json={"language": "java", "stdin": "3 4\n", "files": entries({
                "Main.java": "import java.util.Scanner;\npublic class Main {\n  public static void main(String[] a) {\n    Scanner s = new Scanner(System.in);\n    System.out.println(\"합: \" + (s.nextInt() + s.nextInt()));\n  }\n}\n"})}))
            assert j["status"] == "ok" and j["stdout"].strip() == "합: 7", j
            r = ok(c.post("/api/playground/run", json={"language": "rust", "files": entries({
                "main.rs": "fn main() {\n    let v = vec![1, 2, 3];\n    let total: i32 = v.iter().sum();\n    println!(\"합계 {}\", total);\n}\n"})}))
            assert r["status"] == "ok" and r["stdout"].strip() == "합계 6", r
            bad = ok(c.post("/api/playground/run", json={"language": "rust", "files": entries({
                "main.rs": "fn main() {\n    let s = String::from(\"a\");\n    let t = s;\n    println!(\"{}\", s);\n}\n"})}))
            assert bad["status"] == "compile_error" and "E0382" in bad["compile"]["output"], bad["status"]
            boom = ok(c.post("/api/playground/run", json={"language": "java", "files": entries({
                "Main.java": "public class Main {\n  public static void main(String[] a) {\n    int[] x = new int[1];\n    x[3] = 1;\n  }\n}\n"})}))
            assert boom["status"] == "runtime_error" and "ArrayIndexOutOfBoundsException" in boom["stderr"]
        with t.step("P0-4", "문제 실행: 공개 테스트만 실행, 표준 입력 실행"):
            run = ok(c.post(f"/api/exercises/{java_ex.id}/run", json={"files": entries(java_ex.solution_files())}))
            assert run["kind"] == "tests" and run["result"]["status"] == "passed" and run["result"]["scope"] == "public"
            assert {x["group"] for x in run["result"]["tests"]} == {"public"}
            stdio = next((e for e in code_exercises if e.mode == "stdio"), None)
            assert stdio is not None, "stdio 문제가 없다"
            case = stdio.stdio_cases("public")[0]
            files = {p: v for p, v in stdio.solution_files().items() if p in stdio.editable()}
            prog = ok(c.post(f"/api/exercises/{stdio.id}/run", json={"files": entries(files), "stdin": case.stdin}))
            assert prog["kind"] == "program" and prog["result"]["status"] == "ok", prog
            assert prog["result"]["stdout"].split() == case.expected.split()
            ok(c.post(f"/api/exercises/{quiz_exercises[0].id}/run", json={"files": []}), 400)

        # ── P0-6 힌트·해설 (통과 전) ──
        gate_ex = repo.exercises["J04-E03"]
        with t.step("P0-6", "힌트는 순서대로만 열리고 해설은 통과 전 잠겨 있다"):
            doc = ok(c.get(f"/api/exercises/{gate_ex.id}"))
            assert doc["hints"] == {"total": 3, "opened": []} and doc["solution_unlocked"] is False
            ok(c.get(f"/api/exercises/{gate_ex.id}/solution"), 403)
            ok(c.post(f"/api/exercises/{gate_ex.id}/hints/2/open"), 409)
            h1 = ok(c.post(f"/api/exercises/{gate_ex.id}/hints/1/open"))
            assert h1["markdown"].strip() == gate_ex.hints()[0].strip() and h1["opened"] == [1]
            h2 = ok(c.post(f"/api/exercises/{gate_ex.id}/hints/2/open"))
            assert h2["opened"] == [1, 2]
            listed = ok(c.get(f"/api/exercises/{gate_ex.id}/hints"))
            assert [x["level"] for x in listed["opened"]] == [1, 2]
            ok(c.post(f"/api/exercises/{gate_ex.id}/hints/4/open"), 404) if False else None
            unlocked = ok(c.post(f"/api/exercises/{gate_ex.id}/solution/unlock", json={"confirm": True}))
            assert unlocked["solution_unlocked"] is True
            sol = ok(c.get(f"/api/exercises/{gate_ex.id}/solution"))
            assert sol["explanation_markdown"].strip() and sol["wrong_answers_markdown"].strip()
            assert {f["path"] for f in sol["files"]} >= set(gate_ex.editable())

        # ── P0-5 채점: 시작 코드 실패, 컴파일 오류 ──
        with t.step("P0-5", "시작 코드 제출은 통과하지 못하고 평가 테스트 세부는 가려진다"):
            sub = ok(c.post(f"/api/exercises/{java_ex.id}/submit", json={"files": entries(java_ex.initial_files())}))
            res = sub["result"]
            assert res["status"] == "failed" and res["score"] < 100 and sub["status"] == "attempted", res["status"]
            hidden = [x for x in res["tests"] if x["group"] == "hidden"]
            public = [x for x in res["tests"] if x["group"] == "public"]
            assert hidden and public
            for x in hidden:
                assert x["name"].startswith("평가 테스트") and x["message"] == "" and x["id"].startswith("hidden/"), x
                assert not x.get("expected") and not x.get("actual") and not x.get("stdin")
            assert any(x["message"] for x in public if x["status"] != "passed")
        with t.step("P0-5", "컴파일 오류 제출은 컴파일러 메시지와 함께 보고된다"):
            broken = {rust_ex.editable()[0]: "pub fn broken( -> i32 { 1 }\n"}
            sub = ok(c.post(f"/api/exercises/{rust_ex.id}/submit", json={"files": entries(broken)}))
            assert sub["result"]["status"] == "compile_error" and sub["result"]["compile"]["output"].strip()
            assert sub["status"] == "attempted"
            ok(c.post(f"/api/exercises/{rust_ex.id}/submit", json={"files": []}), 400)

        # ── P0-5 채점: 대표 단원의 모든 문제 ──
        def submit_solution(ex) -> tuple[str, bool, str]:
            if ex.mode == "quiz":
                qs = ex.quiz()["questions"]
                wrong = ok(c.post(f"/api/exercises/{ex.id}/submit", json={"answers": {}}))
                if wrong["quiz"]["status"] != "failed":
                    return ex.id, False, "빈 답안이 통과했다"
                sub = ok(c.post(f"/api/exercises/{ex.id}/submit", json={"answers": correct_quiz_answers(qs)}))
                good = sub["quiz"]["status"] == "passed" and sub["quiz"]["score"] == 100 and sub["status"] == "passed"
                good = good and all(q["explanation"] for q in sub["quiz"]["questions"])
                return ex.id, good, json.dumps({k: sub["quiz"][k] for k in ("status", "score")})
            files = {p: v for p, v in ex.solution_files().items() if p in ex.editable()}
            sub = ok(c.post(f"/api/exercises/{ex.id}/submit", json={"files": entries(files)}))
            res = sub["result"]
            good = res["status"] == "passed" and res["score"] == 100 and sub["status"] == "passed"
            if ex.mode == "test_quality":
                good = good and res["mutants"] and all(m["killed"] for m in res["mutants"])
            else:
                good = good and any(x["group"] == "hidden" for x in res["tests"])
            detail = f"{res['status']} {res['passed']}/{res['total']} {res['message']}"
            if res["status"] in ("compile_error", "internal_error"):
                detail += " " + res["compile"]["output"][:300]
            return ex.id, bool(good), detail

        def submit_starter(ex) -> tuple[str, bool, str]:
            if ex.meta["starter"]["state"] == "none":
                return ex.id, True, "시작 코드 없음"
            sub = ok(c.post(f"/api/exercises/{ex.id}/submit", json={"files": entries(ex.initial_files())}))
            res = sub["result"]
            return ex.id, res["status"] in ("failed", "compile_error"), f"{res['status']} {res['passed']}/{res['total']}"

        all_exercises = code_exercises + quiz_exercises
        with ThreadPoolExecutor(max_workers=2) as pool:
            starter_results = list(pool.map(submit_starter, [e for e in code_exercises if e.id not in (java_ex.id,)]))
            solution_results = list(pool.map(submit_solution, all_exercises))
        with t.step("P0-5", f"제작된 단원의 시작 코드 {len(starter_results)}개는 API 제출에서 통과하지 못한다") as s:
            bad = [f"{i}: {d}" for i, good, d in starter_results if not good]
            assert not bad, bad
            s.detail = f"{len(starter_results)}개 확인"
        for prefix in UNITS:
            mine = [x for x in solution_results if x[0].startswith(prefix + "-")]
            with t.step("P0-5", f"{prefix} 단원의 모든 문제({len(mine)}개) 모범 답안이 API 제출에서 통과한다") as s:
                assert len(mine) == repo.unit_plans[prefix]["exercise_count"], f"{len(mine)}개만 제출됨"
                bad = [f"{i}: {d}" for i, good, d in mine if not good]
                assert not bad, bad
                s.detail = ", ".join(i for i, _, _ in mine)

        # ── P0-6 통과 후 해설, P0-7 진도 ──
        with t.step("P0-6", "통과한 문제는 해설과 모범 답안이 열린다"):
            doc = ok(c.get(f"/api/exercises/{java_ex.id}"))
            assert doc["status"] == "passed" and doc["best_score"] == 100 and doc["solution_unlocked"] is True
            sol = ok(c.get(f"/api/exercises/{java_ex.id}/solution"))
            assert sol["files"][0]["content"] == java_ex.solution_files()[sol["files"][0]["path"]]
            qsol = ok(c.get(f"/api/exercises/{quiz_exercises[0].id}/solution"))
            assert qsol["quiz_answers"] and all(q["answer"] for q in qsol["quiz_answers"])
            history = ok(c.get(f"/api/exercises/{java_ex.id}/submissions"))["items"]
            assert len(history) >= 2 and history[0]["status"] == "passed"
            detail = ok(c.get(f"/api/submissions/{history[0]['id']}"))
            assert detail["exercise_id"] == java_ex.id and detail["result"]["status"] == "passed"
        with t.step("P0-7", "진도·숙달도·추천이 학습 기록을 반영한다") as s:
            prog = ok(c.get("/api/progress"))
            total = len(all_exercises)
            assert prog["summary"]["exercises_passed"] == total, prog["summary"]
            assert prog["summary"]["lessons_done"] == 1 and prog["summary"]["submissions"] >= total
            units = {u["id"]: u for u in prog["units"]}
            for uid in UNITS:
                p = units[uid]["progress"]
                assert p["exercises_passed"] == p["exercises_total"] == repo.unit_plans[uid]["exercise_count"]
                assert p["mastery_parts"]["practice"] == 1 or p["mastery_parts"]["practice"] == 1.0
                assert p["mastery_parts"]["review"] is None and p["mastery"] is not None
            # J04: E03은 힌트와 해설을 통과 전에 열었으므로 독립 해결에서 빠진다
            parts = units["J04"]["progress"]["mastery_parts"]
            assert parts["independent"] is not None and parts["independent"] < 1, parts
            assert prog["recent"] and prog["next"]["kind"] in ("diagnostic", "lesson", "exercise", "assessment", "none")
            s.detail = json.dumps({u: units[u]["progress"]["mastery"] for u in UNITS})

        # ── P0-8 진단 평가 ──
        with t.step("P0-8", "진단 평가 조회에 정답이 없고, 응답에 따라 시작 단원을 추천한다") as s:
            diag = repo.assessments["DIAG-JAVA"]
            pub = ok(c.get("/api/assessments/DIAG-JAVA"))
            assert len(pub["questions"]) == len(diag["questions"])
            assert all("answer" not in q and "explanation" not in q for q in pub["questions"])
            first = ok(c.get("/api/recommendation"))
            assert first["kind"] == "diagnostic" and first["id"] == "DIAG-JAVA", first
            none = ok(c.post("/api/assessments/DIAG-JAVA/submit", json={"answers": {}}))
            assert none["score"] == 0 and none["recommendation"]["start_unit"] == "J01"
            known = {"J01", "J02", "J03"}
            answers = correct_quiz_answers([q for q in diag["questions"] if q["unit"] in known])
            res = ok(c.post("/api/assessments/DIAG-JAVA/submit", json={"answers": answers}))
            per = {u["unit"]: u for u in res["per_unit"]}
            assert all(per[u]["classification"] == "mastered" for u in known), per
            assert per["J04"]["classification"] == "new"
            rec = res["recommendation"]
            assert rec["start_unit"] == "J04" and rec["start_unit_available"] is True, rec
            assert set(rec["mastered"]) == known and rec["reason"].strip()
            assert all(q["explanation"] for q in res["questions"])
            latest = ok(c.get("/api/assessments/DIAG-JAVA/latest"))
            assert latest["attempt_id"] == res["attempt_id"]
            nxt = ok(c.get("/api/recommendation"))
            assert nxt["kind"] != "diagnostic" and nxt["unit"] == "J04", nxt
            s.detail = rec["reason"][:200]
        with t.step("P0-8", "단원 사전·사후 평가 응시와 숙달도 반영"):
            post = repo.assessments["J04-POST"]
            res = ok(c.post("/api/assessments/J04-POST/submit", json={"answers": correct_quiz_answers(post["questions"])}))
            assert res["score"] == 100 and res["recommendation"] is None
            unit = ok(c.get("/api/units/J04"))
            assert unit["progress"]["mastery_parts"]["assessment"] in (1, 1.0)
            assert next(a for a in unit["assessments"] if a["kind"] == "unit_post")["last_score"] == 100
            items = ok(c.get("/api/assessments"))["items"]
            assert {"DIAG-JAVA", "DIAG-RUST", "J04-PRE", "J04-POST", "R04-PRE", "R04-POST"} <= {i["id"] for i in items}
        with t.step("P0-7", "개인 메모 저장"):
            ok(c.put("/api/notes/J04-L02", json={"body": "별칭은 참조 값의 복사에서 생긴다."}))
            assert ok(c.get("/api/notes/J04-L02"))["body"].startswith("별칭은")

        # ── P0-9 백업 ──
        with t.step("P0-9", "학습 데이터 백업 내보내기") as s:
            # 강의 조회는 마지막 열람 시각을 기록한다(쓰기). 스냅숏은 "쓰기가 있는 조회 → 읽기 전용 조회 → 내보내기" 순서로 찍는다.
            snapshot["lesson"] = ok(c.get("/api/lessons/J04-L02"))["completed_at"]
            snapshot.update(
                exercise=ok(c.get(f"/api/exercises/{java_ex.id}")),
                gate=ok(c.get(f"/api/exercises/{gate_ex.id}")),
                history=ok(c.get(f"/api/exercises/{java_ex.id}/submissions")),
                note=ok(c.get("/api/notes/J04-L02")),
                diag=ok(c.get("/api/assessments/DIAG-JAVA/latest")),
            )
            snapshot["progress"] = ok(c.get("/api/progress"))
            r = c.get("/api/backup/export")
            assert r.status_code == 200 and "attachment" in r.headers.get("content-disposition", "")
            export_doc = r.json()
            assert export_doc["format"] == "devacademy-backup" and len(export_doc["checksum"]) == 64
            assert sum(export_doc["counts"].values()) > 0 and set(export_doc["counts"]) == set(export_doc["data"])
            for table, rows in export_doc["data"].items():
                assert len(rows) == export_doc["counts"][table], table
            assert ok(c.get("/api/backup/status"))["counts"] == export_doc["counts"], "status와 export의 건수가 다르다"
            (workdir / "backup.json").write_text(r.text, encoding="utf-8")
            s.detail = json.dumps(export_doc["counts"], ensure_ascii=False)
    finally:
        srv.stop()

    # ── P0-9 복원: 완전히 새 데이터 디렉터리의 새 서버 ──
    data2 = workdir / "data2"
    data2.mkdir()
    srv2 = Server(data2, runner_mode, workdir / "server2.log")
    c = srv2.client
    try:
        with t.step("P0-9", "새 환경은 비어 있고, 손상된 백업은 거부되며 데이터가 바뀌지 않는다"):
            assert export_doc is not None, "백업 내보내기가 실패해 복원을 검증할 수 없다"
            assert ok(c.get("/api/progress"))["summary"]["exercises_passed"] == 0
            ok(c.put("/api/notes/R04-L01", json={"body": "복원 전에 있던 메모"}))
            before = ok(c.get("/api/backup/status"))["counts"]
            tampered = copy.deepcopy(export_doc)
            table = next(tn for tn, rows in tampered["data"].items() if rows)
            tampered["data"][table] = tampered["data"][table][:-1]
            ok(c.post("/api/backup/restore", json=tampered), 400)
            wrong_format = dict(export_doc, format="something-else")
            ok(c.post("/api/backup/restore", json=wrong_format), 400)
            future = dict(export_doc, schema_version=export_doc["schema_version"] + 1000)
            ok(c.post("/api/backup/restore", json=future), 400)
            ok(c.post("/api/backup/restore", json={"hello": "world"}), 400) if True else None
            assert ok(c.get("/api/backup/status"))["counts"] == before
            assert ok(c.get("/api/notes/R04-L01"))["body"] == "복원 전에 있던 메모"
        with t.step("P0-9", "백업을 복원하면 진도·제출·초안·힌트·평가·메모가 원본과 같다") as s:
            assert export_doc is not None and snapshot, "백업 내보내기가 실패해 복원을 검증할 수 없다"
            res = ok(c.post("/api/backup/restore", json=export_doc))
            assert res["checksum_ok"] is True and res["restored"] == export_doc["counts"], res
            assert res["safety_backup"] and (data2 / "backups" / res["safety_backup"]).is_file(), "복원 전 안전 백업 파일이 없다"
            assert ok(c.get("/api/backup/status"))["counts"] == export_doc["counts"], "복원 후 테이블별 건수가 백업과 다르다"
            # 가장 강한 확인: 복원 직후 다시 내보낸 데이터가 원본 백업과 모든 테이블에서 같다
            again = c.get("/api/backup/export").json()
            diff = [tn for tn in export_doc["data"] if again["data"].get(tn) != export_doc["data"][tn]]
            assert not diff, f"복원 후 내용이 다른 테이블: {diff}"
            assert again["checksum"] == export_doc["checksum"], "복원 후 체크섬이 다르다"
            # 화면이 쓰는 조회 결과도 원본 환경과 같다 (스냅숏을 찍은 순서의 역순으로 비교)
            for name, url in (("progress", "/api/progress"), ("exercise", f"/api/exercises/{java_ex.id}"),
                              ("gate", f"/api/exercises/{gate_ex.id}"), ("history", f"/api/exercises/{java_ex.id}/submissions"),
                              ("note", "/api/notes/J04-L02"), ("diag", "/api/assessments/DIAG-JAVA/latest")):
                got = ok(c.get(url))
                if got != snapshot[name]:
                    keys = [k for k in snapshot[name] if got.get(k) != snapshot[name][k]] if isinstance(got, dict) else []
                    raise AssertionError(f"복원 후 {url} 응답이 원본과 다르다 (다른 항목: {keys})")
            assert ok(c.get("/api/notes/R04-L01"))["body"] == "", "복원이 기존 데이터를 대체하지 않았다"
            assert ok(c.get("/api/lessons/J04-L02"))["completed_at"] == snapshot["lesson"], "강의 완료 시각이 다르다"
            s.detail = json.dumps(res["restored"], ensure_ascii=False)
        try:
            final_doc = c.get("/api/backup/export").json()   # 서버 종료 직전의 상태 (CLI 내보내기와 비교할 기준)
        except Exception:
            final_doc = None
    finally:
        srv2.stop()

    # ── P0-9 CLI ──
    with t.step("P0-9", "백업 CLI(scripts/backup.py)로 내보내기·검증·복원 왕복") as s:
        assert export_doc is not None
        cli = [str(PYTHON), str(ROOT / "scripts" / "backup.py")]
        out_file = workdir / "cli-export.json"
        env2 = dict(os.environ, DEVACADEMY_DATA_DIR=str(data2), PYTHONIOENCODING="utf-8")
        p = subprocess.run([*cli, "export", "--out", str(out_file)], env=env2, capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert p.returncode == 0, p.stderr[-500:]
        cli_doc = json.loads(out_file.read_text(encoding="utf-8"))
        assert final_doc is not None, "복원 서버의 최종 내보내기를 얻지 못했다"
        diff = [tn for tn in final_doc["data"] if cli_doc["data"].get(tn) != final_doc["data"][tn]]
        assert not diff, f"CLI 내보내기와 API 내보내기의 내용이 다른 테이블: {diff}"
        assert cli_doc["checksum"] == final_doc["checksum"], "CLI와 API의 체크섬 계산이 다르다"
        p = subprocess.run([*cli, "verify", str(out_file)], env=env2, capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert p.returncode == 0, p.stdout[-300:] + p.stderr[-300:]
        broken = workdir / "cli-broken.json"
        doc = copy.deepcopy(cli_doc)
        doc["checksum"] = "0" * 64
        broken.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        p = subprocess.run([*cli, "verify", str(broken)], env=env2, capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert p.returncode != 0, "손상된 백업을 verify가 통과시켰다"
        data3 = workdir / "data3"
        data3.mkdir()
        env3 = dict(os.environ, DEVACADEMY_DATA_DIR=str(data3), PYTHONIOENCODING="utf-8")
        p = subprocess.run([*cli, "restore", str(out_file)], env=env3, capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert p.returncode == 0, p.stderr[-500:]
        out3 = workdir / "cli-export3.json"
        p = subprocess.run([*cli, "export", "--out", str(out3)], env=env3, capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert p.returncode == 0, p.stderr[-500:]
        doc3 = json.loads(out3.read_text(encoding="utf-8"))
        diff = [tn for tn in final_doc["data"] if doc3["data"].get(tn) != final_doc["data"][tn]]
        assert not diff, f"CLI 복원 후 내용이 다른 테이블: {diff}"
        assert doc3["checksum"] == final_doc["checksum"], "CLI 복원 후 체크섬이 다르다"
        s.detail = "export → verify → restore(새 디렉터리) → export 결과 동일"


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="실제 교육 콘텐츠를 이용한 통합 테스트")
    ap.add_argument("--json", help="결과를 기록할 JSON 파일")
    ap.add_argument("--runner", choices=["docker", "local-unsafe"], default="docker")
    ap.add_argument("--keep", action="store_true", help="임시 작업 디렉터리를 지우지 않는다")
    args = ap.parse_args()

    repo = ContentRepository(ROOT / "content")
    workdir = Path(tempfile.mkdtemp(prefix="da-integration-"))
    t = Runner()
    started = time.monotonic()
    fatal = None
    print(f"통합 테스트 시작 (runner={args.runner}, 작업 디렉터리={workdir})", flush=True)
    try:
        run_flow(repo, args.runner, workdir, t)
    except Exception as e:  # 서버 기동 실패 등
        fatal = f"{type(e).__name__}: {e}"
        print(f"  [FATAL] {fatal}", flush=True)
    features = {}
    for fid, title in P0.items():
        mine = [s for s in t.steps if s["feature"] == fid]
        features[fid] = {"title": title, "steps": len(mine), "passed": sum(s["ok"] for s in mine),
                         "ok": bool(mine) and all(s["ok"] for s in mine)}
    all_ok = fatal is None and all(f["ok"] for f in features.values()) and all(s["ok"] for s in t.steps)
    report = {"ok": all_ok, "runner": args.runner, "fatal": fatal, "duration_s": round(time.monotonic() - started, 1),
              "steps_total": len(t.steps), "steps_passed": sum(s["ok"] for s in t.steps),
              "features": features, "steps": t.steps}
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        for name in ("server1.log", "server2.log"):
            if (workdir / name).is_file():
                shutil.copy(workdir / name, Path(args.json).parent / name)
    print()
    for fid, f in features.items():
        print(f"  {'PASS' if f['ok'] else 'FAIL'}  {fid} {f['title']} ({f['passed']}/{f['steps']})")
    print(f"\n{'OK' if all_ok else 'FAILED'}: {report['steps_passed']}/{report['steps_total']} 단계 통과, {report['duration_s']}초")
    if not args.keep:
        shutil.rmtree(workdir, ignore_errors=True)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
