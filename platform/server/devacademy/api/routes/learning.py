"""진도, 추천, 평가, 노트."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from ...runner import grading
from .. import mastery as M
from .. import views as V
from ..deps import get_state
from ..errors import not_available, not_found
from ..redact import public_quiz_questions
from ..schemas import AnswersBody, NoteBody
from ..state import AppState

router = APIRouter(prefix="/api")


@router.get("/progress")
def progress(state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    snap = state.store.snapshot()
    units = []
    for uid in V.curriculum_order(repo):
        p = V.unit_progress(repo, snap, uid)
        if uid in repo.units or p["status"] != "not_started":
            units.append({"id": uid, "title": V.unit_title(repo, uid), "track": V.unit_track(repo, uid),
                          "available": uid in repo.units, "progress": p})
    recent = [{"kind": a["kind"], "id": a["target_id"], "title": V.item_title(repo, a["target_id"]), "at": a["at"],
               "detail": a["detail"]} for a in state.store.activity_recent(20)]
    return {
        "summary": {
            "lessons_done": sum(1 for lid in repo.lessons if snap.lesson_completed(lid)),
            "lessons_available": len(repo.lessons),
            "exercises_passed": sum(1 for eid in repo.exercises if snap.exercise(eid).passed),
            "exercises_available": len(repo.exercises),
            "exercises_planned": len(repo.exercise_plans),
            "submissions": snap.submissions_total,
            "hints_opened": snap.hints_total,
            "independent_solves": sum(1 for eid in repo.exercises if snap.exercise(eid).independent),
            "last_activity_at": snap.last_activity_at,
        },
        "units": units,
        "recent": recent,
        "next": V.recommendation(repo, snap),
    }


@router.get("/recommendation")
def recommendation(state: AppState = Depends(get_state)) -> dict:
    return V.recommendation(state.repo, state.store.snapshot())


# ───────────────────────── 평가 ─────────────────────────

def _assessment_track(doc: dict) -> str:
    if doc.get("track"):
        return doc["track"]
    unit = doc.get("unit") or ""
    return "java" if unit.startswith("J") else ("rust" if unit.startswith("R") else "all")


def _get_assessment(repo, assessment_id: str) -> dict:
    doc = repo.assessments.get(assessment_id)
    if doc is None:
        planned = {a.get("id") for a in repo.program.get("assessments") or []}
        for uid in repo.unit_plans:
            planned |= {f"{uid}-PRE", f"{uid}-POST"}
        if assessment_id in planned:
            raise not_available(f"아직 제작되지 않은 평가다: {assessment_id}")
        raise not_found(f"평가를 찾을 수 없다: {assessment_id}")
    return doc


@router.get("/assessments")
def list_assessments(state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    snap = state.store.snapshot()
    items = []
    for aid, doc in repo.assessments.items():
        rec = snap.assessments.get(aid)
        items.append({"id": aid, "kind": doc.get("kind", ""), "title": doc.get("title", aid),
                      "description": doc.get("description", ""), "track": _assessment_track(doc),
                      "unit": doc.get("unit"), "questions": len(doc.get("questions") or []),
                      "attempts": rec.attempts if rec else 0, "last_score": rec.last_score if rec else None,
                      "last_attempt_at": rec.last_attempt_at if rec else None})
    return {"items": items}


@router.get("/assessments/{assessment_id}")
def get_assessment(assessment_id: str, state: AppState = Depends(get_state)) -> dict:
    doc = _get_assessment(state.repo, assessment_id)
    return {"id": assessment_id, "kind": doc.get("kind", ""), "title": doc.get("title", assessment_id),
            "description": doc.get("description", ""), "track": _assessment_track(doc), "unit": doc.get("unit"),
            "covers": list(doc.get("covers") or ([doc["unit"]] if doc.get("unit") else [])),
            "time_limit_minutes": doc.get("time_limit_minutes"),
            "questions": public_quiz_questions(doc.get("questions") or [])}


def evaluate_assessment(repo, doc: dict, answers: dict) -> dict:
    """평가 채점 결과 (submit 응답에서 attempt_id·created_at을 뺀 부분)."""
    questions = doc.get("questions") or []
    q = grading.grade_quiz(questions, answers)
    titles = {uid: V.unit_title(repo, uid) for uid in V.all_unit_ids(repo)}
    per_unit = M.per_unit_breakdown(q["questions"], titles, doc.get("thresholds"), default_unit=doc.get("unit"))
    reco = None
    if doc.get("kind") == "diagnostic":
        track = _assessment_track(doc)
        if track not in V.TRACKS:
            first = next((p["unit"] for p in per_unit), "J")
            track = "java" if first.startswith("J") else "rust"
        reco = M.diagnostic_recommendation(track, V.track_unit_ids(repo, track), per_unit, titles, set(repo.units))
    return {"score": q["score"], "passed": q["passed"], "total": q["total"], "questions": q["questions"],
            "per_unit": per_unit, "recommendation": reco}


@router.post("/assessments/{assessment_id}/submit")
def submit_assessment(assessment_id: str, body: AnswersBody, state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    doc = _get_assessment(repo, assessment_id)
    result = evaluate_assessment(repo, doc, body.answers)
    rec = state.store.attempt_add(assessment_id=assessment_id, kind=doc.get("kind", ""), unit_id=doc.get("unit"),
                                  answers=body.answers, score=result["score"], passed=result["passed"],
                                  total=result["total"], result=result)
    return {"attempt_id": rec["id"], "created_at": rec["created_at"], **result}


@router.get("/assessments/{assessment_id}/latest")
def latest_attempt(assessment_id: str, state: AppState = Depends(get_state)) -> dict:
    row = state.store.attempt_latest(assessment_id)
    if row is None:
        if assessment_id not in state.repo.assessments:
            _get_assessment(state.repo, assessment_id)
        raise not_found(f"응시 기록이 없다: {assessment_id}")
    return {"attempt_id": row["id"], "created_at": row["created_at"], **row["result"]}


# ───────────────────────── 노트 ─────────────────────────

def _note_target(state: AppState, target_id: str) -> None:
    repo = state.repo
    if V.id_kind(target_id) is None or not (target_id in repo.known_ids() or target_id in repo.units):
        raise not_found(f"노트를 붙일 단원·강의·문제를 찾을 수 없다: {target_id}")


@router.get("/notes/{target_id}")
def get_note(target_id: str, state: AppState = Depends(get_state)) -> dict:
    _note_target(state, target_id)
    note = state.store.note_get(target_id)
    return {"target_id": target_id, "body": note["body"] if note else "", "updated_at": note["updated_at"] if note else None}


@router.put("/notes/{target_id}")
def put_note(target_id: str, body: NoteBody, state: AppState = Depends(get_state)) -> dict:
    _note_target(state, target_id)
    at = state.store.note_put(target_id, body.body)
    return {"target_id": target_id, "body": body.body, "updated_at": at}
