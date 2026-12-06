"""문제·예제 단위 검증 (docs/EXERCISE_SPEC.md 6절, docs/TEST_SPEC.md).

모범 답안이 실제로 컴파일되고 모든 테스트를 통과하는지, 시작 코드가 선언한 상태인지,
변이(대표 오답) 구현이 테스트에 검출되는지를 실제 실행으로 확인한다.
"""
from __future__ import annotations

from ..content.repository import Example, Exercise
from . import grading
from .grading import grade, grade_quiz


def _check(name: str, ok: bool, detail: str = "") -> dict:
    return {"check": name, "ok": bool(ok), "detail": detail}


def _summary(result: dict) -> str:
    parts = [f"status={result['status']}", f"{result['passed']}/{result['total']}"]
    if result.get("message"):
        parts.append(result["message"])
    failed = [t["name"] for t in result.get("tests", []) if t["status"] != "passed"][:5]
    if failed:
        parts.append("실패: " + ", ".join(failed))
    bad_static = [c["id"] for c in result.get("static_checks", []) if not c["passed"]]
    if bad_static:
        parts.append("정적 검사 실패: " + ", ".join(bad_static))
    if result["status"] in ("compile_error", "internal_error") and result["compile"]["output"]:
        parts.append(result["compile"]["output"][:600])
    return " | ".join(parts)


def verify_exercise(ex: Exercise, *, mode: str | None = None) -> dict:
    """문제 하나를 실제로 실행해 검증한다. 반환: {id, ok, checks:[{check, ok, detail}]}."""
    checks: list[dict] = []
    grading_mode = ex.mode

    if grading_mode == "quiz":
        quiz = ex.quiz() or {}
        questions = quiz.get("questions", [])
        checks.append(_check("quiz.questions", 3 <= len(questions) <= 8, f"{len(questions)}문항"))
        for q in questions:
            if q["type"] in ("single", "multi"):
                option_ids = {o["id"] for o in q.get("options", [])}
                bad = [a for a in q["answer"] if a not in option_ids]
                checks.append(_check(f"quiz.{q['id']}.answer", not bad, f"선택지에 없는 정답: {bad}" if bad else ""))
        correct = {q["id"]: (q["answer"] if q["type"] == "multi" else q["answer"][0]) for q in questions}
        full = grade_quiz(questions, correct)
        checks.append(_check("quiz.correct_answers_pass", full["status"] == "passed" and full["score"] == 100,
                             f"score={full['score']}"))
        empty = grade_quiz(questions, {})
        checks.append(_check("quiz.empty_answers_fail", empty["score"] == 0, f"score={empty['score']}"))
        return {"id": ex.id, "ok": all(c["ok"] for c in checks), "checks": checks}

    if grading_mode == "rubric":
        checks.append(_check("rubric.items", len(ex.meta["grading"].get("rubric", [])) >= 3, "루브릭 항목 3개 이상"))
        return {"id": ex.id, "ok": all(c["ok"] for c in checks), "checks": checks}

    bundle = ex.bundle()
    solution = ex.solution_files()
    missing = [p for p in ex.editable() if p not in solution]
    checks.append(_check("solution.files", not missing, f"모범 답안에 없는 편집 대상 파일: {missing}" if missing else ""))
    if missing:
        return {"id": ex.id, "ok": False, "checks": checks}

    # 1. 모범 답안: 모든 테스트와 정적 검사 통과
    res = grade(bundle, solution, scope="all", mode=mode)
    checks.append(_check("solution.passes_all", res["status"] == "passed", _summary(res)))
    if grading_mode == "test_quality":
        alive = [m["id"] for m in res.get("mutants", []) if not m["killed"]]
        checks.append(_check("solution.kills_all_mutants", res["status"] == "passed" and not alive,
                             f"검출하지 못한 변이: {alive}" if alive else f"변이 {len(res.get('mutants', []))}개 모두 검출"))
    else:
        public = [t for t in res["tests"] if t["group"] == "public"]
        hidden = [t for t in res["tests"] if t["group"] == "hidden"]
        checks.append(_check("tests.public_and_hidden", len(public) >= 1 and len(hidden) >= 1,
                             f"공개 {len(public)}개, 평가 {len(hidden)}개"))

    # 2. 시작 코드 상태
    state = ex.meta["starter"]["state"]
    starter = ex.starter_files()
    if state == "none":
        checks.append(_check("starter.none", not any(p in starter for p in ex.editable()), "시작 코드가 없어야 한다"))
    else:
        missing = [p for p in ex.editable() if p not in starter]
        checks.append(_check("starter.files", not missing, f"시작 코드에 없는 편집 대상 파일: {missing}" if missing else ""))
        if not missing:
            sres = grade(bundle, starter, scope="all", mode=mode)
            if state == "compile_error":
                expected = ex.meta["starter"].get("expected_errors", [])
                out = sres["compile"]["output"]
                absent = [e for e in expected if e not in out]
                ok = sres["status"] == "compile_error" and sres["compile"]["stage"] == "source" and not absent
                checks.append(_check("starter.compile_error", ok,
                                     f"status={sres['status']}, stage={sres['compile']['stage']}, 누락된 기대 오류: {absent}"))
            else:
                compiled = sres["status"] not in ("compile_error", "internal_error", "timeout") or (
                    grading_mode == "test_quality" and sres["status"] != "internal_error" and sres["compile"]["ok"])
                checks.append(_check(f"starter.{state}.compiles", compiled, _summary(sres)))
                checks.append(_check(f"starter.{state}.not_accepted", sres["status"] != "passed", _summary(sres)))

    # 3. 변이(대표 오답) 검출
    if grading_mode in ("unit_test", "stdio"):
        mutants = ex.mutants()
        checks.append(_check("mutants.count", len(mutants) >= 2, f"{len(mutants)}개 (2개 이상 필요)"))
        for m in mutants:
            files = {**solution, **m["files"]}
            mres = grade(bundle, files, scope="all", mode=mode)
            compiled = mres["status"] not in ("compile_error", "internal_error")
            failing = [t for t in mres["tests"] if t["status"] != "passed"]
            checks.append(_check(f"mutant.{m['id']}.detected", compiled and mres["status"] == "failed" and bool(failing),
                                 _summary(mres)))
    return {"id": ex.id, "ok": all(c["ok"] for c in checks), "checks": checks}


def verify_example(ex: Example, *, mode: str | None = None) -> dict:
    meta = ex.meta
    files = ex.files()
    if not files:
        return {"id": ex.id, "ok": False, "problems": ["예제 소스 파일이 없다"]}
    res = grading.check_example(meta["language"], meta["kind"], files, meta.get("expected", {}),
                                meta.get("stdin", ""), mode=mode)
    out = {"id": ex.id, "ok": res["ok"], "problems": res["problems"]}
    if not res["ok"]:
        run = res["run"]
        out["actual"] = {"status": run["status"], "stdout": run["stdout"][:1500], "stderr": run["stderr"][:1500],
                         "compile": run["compile"]["output"][:1500]}
    return out
