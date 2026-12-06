"""실습 문제: 조회, 초안, 실행, 제출, 제출 이력, 힌트, 해설, 루브릭.

채점·실행 핸들러는 동기 함수다(FastAPI가 스레드풀에서 실행). 샌드박스 작업은 RunnerGate.slot()으로
동시에 최대 2개만 돈다. 응답과 저장 직전에 가림 규칙(redact)을 적용한다.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from ...content.repository import ContentRepository, Exercise
from ...runner import grading
from ...runner.grading import SubmissionError
from ...store.db import HintOrderError
from .. import views as V
from ..deps import get_state
from ..errors import bad_request, conflict, locked, not_available, not_found
from ..redact import public_quiz_questions, redact_grade_result
from ..schemas import FilesBody, RubricBody, RunBody, SubmitBody, UnlockBody
from ..state import AppState

router = APIRouter(prefix="/api")

CODE_MODES = ("stdio", "unit_test", "test_quality")
PUBLIC_CASE_CHARS = 2000


def get_exercise(repo: ContentRepository, exercise_id: str) -> Exercise:
    ex = repo.exercises.get(exercise_id)
    if ex is None:
        if exercise_id in repo.exercise_plans:
            raise not_available(f"아직 제작되지 않은 문제다: {exercise_id}")
        raise not_found(f"문제를 찾을 수 없다: {exercise_id}")
    return ex


def solution_unlocked(ex: Exercise, snap) -> bool:
    """통과했거나 학습자가 열람을 선택함. rubric 방식은 제출 후 모범 답안과 비교하며 점검하므로 제출하면 열린다."""
    return snap.solution_unlocked(ex.id) or (V.ex_mode(ex) == "rubric" and ex.id in snap.submitted)


def _limits(ex: Exercise) -> dict:
    try:
        lim = ex.limits()
        return {"compile_timeout_s": lim.compile_timeout_s, "run_timeout_s": lim.run_timeout_s, "memory_mb": lim.memory_mb}
    except Exception:
        return {"compile_timeout_s": 0, "run_timeout_s": 0, "memory_mb": 0}


def _public_tests(ex: Exercise, mode: str) -> list[dict]:
    if mode == "unit_test":
        return [{"name": path.rsplit("/", 1)[-1], "kind": "file", "path": path, "content": content}
                for path, content in ex.test_files("public").items()]
    if mode == "stdio":
        return [{"name": c.name, "kind": "case", "stdin": c.stdin[:PUBLIC_CASE_CHARS],
                 "expected": c.expected[:PUBLIC_CASE_CHARS]} for c in ex.stdio_cases("public")]
    return []


@router.get("/exercises/{exercise_id}")
def get_exercise_detail(exercise_id: str, state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    ex = get_exercise(repo, exercise_id)
    snap = state.store.snapshot()
    meta = ex.meta
    mode = V.ex_mode(ex)
    grading_meta = meta.get("grading") or {}
    starter_all = ex.starter_files()
    checked = state.store.rubric_get(exercise_id)
    quiz = None
    if mode == "quiz":
        quiz = {"questions": public_quiz_questions((ex.quiz() or {}).get("questions") or [])}
    siblings = repo.unit_exercises(ex.unit)
    idx = next((i for i, e in enumerate(siblings) if e.id == exercise_id), -1)
    prev_e = siblings[idx - 1] if idx > 0 else None
    next_e = siblings[idx + 1] if 0 <= idx < len(siblings) - 1 else None
    rec = snap.exercise(exercise_id)
    return {
        "id": ex.id, "title": ex.title, "language": meta.get("language", ""), "unit": ex.unit,
        "unit_title": V.unit_title(repo, ex.unit), "type": meta.get("type", ""), "level": meta.get("level", 1),
        "estimated_minutes": meta.get("estimated_minutes", 0), "tags": list(meta.get("tags") or []),
        "objectives": list(meta.get("objectives") or []),
        "prerequisites": V.prerequisite_refs(repo, meta.get("prerequisites")),
        "related_lessons": [{"id": lid, "title": V.item_title(repo, lid), "available": lid in repo.lessons}
                            for lid in meta.get("related_lessons") or []],
        "grading": {
            "mode": mode, "pass_score": V.ex_pass_score(ex),
            "static_checks": [{"id": c.get("id", ""), "description": c.get("description", "")}
                              for c in grading_meta.get("static_checks") or []],
            "rubric": [{"id": r.get("id", ""), "description": r.get("description", ""), "checked": r.get("id") in checked}
                       for r in V.ex_rubric(ex)],
        },
        "limits": _limits(ex),
        "statement_markdown": ex.statement(),
        "starter": {"state": (meta.get("starter") or {}).get("state", "none"),
                    "files": [{"path": p, "content": starter_all.get(p, "")} for p in ex.editable()]},
        "readonly_files": [{"path": p, "content": starter_all[p]} for p in ex.readonly() if p in starter_all],
        "public_tests": _public_tests(ex, mode),
        "quiz": quiz,
        "hints": {"total": len(ex.hints()), "opened": snap.hints.get(exercise_id, [])},
        "draft": state.store.draft_get(exercise_id),
        "status": snap.exercise_status(exercise_id), "best_score": rec.best_score, "attempts": rec.attempts,
        "solution_unlocked": solution_unlocked(ex, snap),
        "prev": {"id": prev_e.id, "title": prev_e.title} if prev_e else None,
        "next": {"id": next_e.id, "title": next_e.title} if next_e else None,
    }


# ───────────────────────── 초안 ─────────────────────────

@router.put("/exercises/{exercise_id}/draft")
def put_draft(exercise_id: str, body: FilesBody, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    files = V.files_to_dict(body.files, allowed=ex.editable())
    return {"updated_at": state.store.draft_put(exercise_id, V.dict_to_files(files))}


@router.delete("/exercises/{exercise_id}/draft")
def delete_draft(exercise_id: str, state: AppState = Depends(get_state)) -> dict:
    get_exercise(state.repo, exercise_id)
    state.store.draft_delete(exercise_id)
    return {"deleted": True}


# ───────────────────────── 실행과 제출 ─────────────────────────

def _code_files(ex: Exercise, entries) -> tuple[dict[str, str], object]:
    """제출 파일을 검증한다. 반환: (파일, 채점 묶음)."""
    if entries is None:
        raise bad_request("files가 필요하다")
    files = V.files_to_dict(entries)
    try:
        bundle = ex.bundle()
        grading.sanitize_submission(bundle, files)
    except SubmissionError as e:
        raise bad_request(str(e)) from e
    return files, bundle


@router.post("/exercises/{exercise_id}/run")
def run_exercise(exercise_id: str, body: RunBody, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    mode = V.ex_mode(ex)
    if mode not in CODE_MODES:
        raise bad_request(f"이 채점 방식({mode})은 실행을 지원하지 않는다")
    files, bundle = _code_files(ex, body.files)
    state.runner.require(ex.language)
    if mode == "stdio":
        stdin = body.stdin
        if stdin is None:
            public = ex.stdio_cases("public")
            stdin = public[0].stdin if public else ""
        clean = grading.sanitize_submission(bundle, files)
        with state.runner.slot():
            result = grading.run_program(ex.language, clean, stdin, limits=ex.limits())
        return {"kind": "program", "result": result}
    try:
        with state.runner.slot():
            result = grading.grade(bundle, files, scope="public")
    except SubmissionError as e:
        raise bad_request(str(e)) from e
    return {"kind": "tests", "result": redact_grade_result(result)}


@router.post("/exercises/{exercise_id}/submit")
def submit_exercise(exercise_id: str, body: SubmitBody, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    mode = V.ex_mode(ex)
    store = state.store
    result = None
    quiz_result = None
    if mode == "quiz":
        if body.answers is None:
            raise bad_request("퀴즈 문제는 answers가 필요하다")
        questions = (ex.quiz() or {}).get("questions") or []
        quiz_result = grading.grade_quiz(questions, body.answers, V.ex_pass_score(ex))
        rec = store.submission_add(
            exercise_id=ex.id, unit_id=ex.unit, mode=mode, status=quiz_result["status"], score=quiz_result["score"],
            passed=quiz_result["passed"], total=quiz_result["total"], counted=True, answers=body.answers,
            quiz=quiz_result, activity_detail=f"퀴즈 제출: {quiz_result['score']}점")
    elif mode == "rubric":
        files = None
        if body.files is not None:
            files = V.dict_to_files(V.files_to_dict(body.files, allowed=ex.editable()))
        items = [r.get("id") for r in V.ex_rubric(ex)]
        checked = store.rubric_get(ex.id)
        n = sum(1 for i in items if i in checked)
        score = (100 * n) // len(items) if items else 100
        status = "passed" if n == len(items) else "failed"
        rec = store.submission_add(
            exercise_id=ex.id, unit_id=ex.unit, mode=mode, status=status, score=score, passed=n, total=len(items),
            counted=True, files=files, save_draft=files is not None, activity_detail=f"자가 점검 제출: {n}/{len(items)}")
    elif mode in CODE_MODES:
        files, bundle = _code_files(ex, body.files)
        state.runner.require(ex.language)
        try:
            with state.runner.slot():
                raw = grading.grade(bundle, files, scope="all")
        except SubmissionError as e:
            raise bad_request(str(e)) from e
        result = redact_grade_result(raw)
        editable_files = [{"path": p, "content": files[p]} for p in ex.editable() if p in files]
        counted = result["status"] != "internal_error"
        rec = store.submission_add(
            exercise_id=ex.id, unit_id=ex.unit, mode=mode, status=result["status"], score=result["score"],
            passed=result["passed"], total=result["total"], counted=counted, files=editable_files, result=result,
            save_draft=True, activity_detail=f"제출: {result['status']} {result['score']}점")
    else:
        raise bad_request(f"지원하지 않는 채점 방식: {mode}")
    snap = store.snapshot()
    exrec = snap.exercise(ex.id)
    return {
        "submission_id": rec["id"], "created_at": rec["created_at"],
        "result": result, "quiz": quiz_result,
        "status": snap.exercise_status(ex.id), "best_score": exrec.best_score or 0,
        "first_pass": rec["first_pass"], "hints_used": rec["hints_used"],
        "solution_unlocked": solution_unlocked(ex, snap),
    }


@router.get("/exercises/{exercise_id}/submissions")
def list_submissions(exercise_id: str, state: AppState = Depends(get_state)) -> dict:
    get_exercise(state.repo, exercise_id)
    return {"items": state.store.submissions_list(exercise_id)}


@router.get("/submissions/{submission_id}")
def get_submission(submission_id: int, state: AppState = Depends(get_state)) -> dict:
    sub = state.store.submission_get(submission_id)
    if sub is None:
        raise not_found(f"제출 기록을 찾을 수 없다: {submission_id}")
    return {"id": sub["id"], "exercise_id": sub["exercise_id"], "created_at": sub["created_at"],
            "files": sub["files"] or [], "answers": sub["answers"], "result": sub["result"], "quiz": sub["quiz"]}


# ───────────────────────── 힌트 ─────────────────────────

@router.post("/exercises/{exercise_id}/hints/{level}/open")
def open_hint(exercise_id: str, level: int, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    if not 1 <= level <= 3:
        raise bad_request("힌트 단계는 1~3이다")
    hints = ex.hints()
    if level > len(hints):
        raise not_found(f"이 문제에는 힌트 {level}단계가 없다")
    try:
        _, opened = state.store.hint_open(exercise_id, level)
    except HintOrderError as e:
        raise conflict(str(e)) from e
    return {"level": level, "markdown": hints[level - 1], "opened": opened, "total": len(hints)}


@router.get("/exercises/{exercise_id}/hints")
def get_hints(exercise_id: str, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    hints = ex.hints()
    opened = [lv for lv in state.store.hint_levels(exercise_id) if lv <= len(hints)]
    return {"total": len(hints), "opened": [{"level": lv, "markdown": hints[lv - 1]} for lv in opened]}


# ───────────────────────── 해설 ─────────────────────────

@router.post("/exercises/{exercise_id}/solution/unlock")
def unlock_solution(exercise_id: str, body: UnlockBody, state: AppState = Depends(get_state)) -> dict:
    get_exercise(state.repo, exercise_id)
    if not body.confirm:
        raise bad_request("해설을 열려면 confirm: true가 필요하다")
    snap = state.store.snapshot()
    state.store.solution_unlock(exercise_id, before_pass=not snap.exercise(exercise_id).passed)
    return {"solution_unlocked": True}


@router.get("/exercises/{exercise_id}/solution")
def get_solution(exercise_id: str, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    snap = state.store.snapshot()
    if not solution_unlocked(ex, snap):
        raise locked("해설과 모범 답안은 통과하거나 열람을 선택한 뒤에 볼 수 있다")
    mode = V.ex_mode(ex)
    quiz_answers = None
    files: list[dict] = []
    if mode == "quiz":
        questions = (ex.quiz() or {}).get("questions") or []
        quiz_answers = grading.grade_quiz(questions, {})["questions"]
    else:
        files = V.dict_to_files(ex.solution_files())
    return {
        "files": files,
        "explanation_markdown": ex.explanation(),
        "wrong_answers_markdown": ex.wrong_answers(),
        "quiz_answers": quiz_answers,
        "mutants": [{"id": m.get("id", ""), "description": m.get("description", "")} for m in ex.meta.get("mutants") or []],
    }


# ───────────────────────── 루브릭 ─────────────────────────

@router.put("/exercises/{exercise_id}/rubric")
def put_rubric(exercise_id: str, body: RubricBody, state: AppState = Depends(get_state)) -> dict:
    ex = get_exercise(state.repo, exercise_id)
    items = V.ex_rubric(ex)
    ids = [r.get("id") for r in items]
    unknown = [c for c in body.checked if c not in ids]
    if unknown:
        raise bad_request(f"루브릭 항목이 아니다: {', '.join(unknown)}")
    state.store.rubric_set(exercise_id, body.checked)
    checked = set(body.checked)
    return {"rubric": [{"id": r.get("id"), "description": r.get("description", ""), "checked": r.get("id") in checked}
                       for r in items]}
