"""응답 본문을 만드는 공통 도우미. 콘텐츠 색인(ContentRepository)과 학습 기록 요약(LearnerSnapshot)을 조합한다.

콘텐츠는 제작 중일 수 있으므로 메타데이터 필드가 빠져 있어도 예외 대신 기본값을 쓴다.
"""
from __future__ import annotations

import re

from ..content.repository import ContentRepository, Exercise, Lesson
from ..runner.grading import MAX_FILE_BYTES, MAX_FILES
from ..store import LearnerSnapshot
from . import mastery as M
from .errors import bad_request

TRACKS = ("java", "rust")
UNIT_ID = re.compile(r"^[JR][0-9]{2}$")
LESSON_ID = re.compile(r"^[JR][0-9]{2}-L[0-9]{2}$")
EXERCISE_ID = re.compile(r"^[JR][0-9]{2}-E[0-9]{2}$")


# ───────────────────────── 파일 묶음 ─────────────────────────

def files_to_dict(entries, *, allowed: list[str] | None = None) -> dict[str, str]:
    """[{path, content}] → {path: content}. 중복·위험한 경로·크기 초과는 400."""
    out: dict[str, str] = {}
    if len(entries) > MAX_FILES:
        raise bad_request(f"파일 수가 너무 많다 (최대 {MAX_FILES}개)")
    for e in entries:
        path, content = (e.path, e.content) if hasattr(e, "path") else (e["path"], e["content"])
        norm = path.replace("\\", "/")
        if not norm or norm.startswith("/") or ":" in norm or any(p in ("", ".", "..") for p in norm.split("/")):
            raise bad_request(f"허용되지 않는 파일 경로: {path!r}")
        if norm in out:
            raise bad_request(f"같은 경로의 파일이 두 번 들어 있다: {path}")
        if len(content.encode("utf-8")) > MAX_FILE_BYTES:
            raise bad_request(f"파일이 너무 크다 (최대 {MAX_FILE_BYTES // 1024}KB): {path}")
        if allowed is not None and norm not in allowed:
            raise bad_request(f"편집 대상 파일이 아니다: {path}")
        out[norm] = content
    return out


def dict_to_files(files: dict[str, str]) -> list[dict]:
    return [{"path": p, "content": c} for p, c in files.items()]


# ───────────────────────── ID와 제목 ─────────────────────────

def id_kind(item_id: str) -> str | None:
    if UNIT_ID.match(item_id):
        return "unit"
    if LESSON_ID.match(item_id):
        return "lesson"
    if EXERCISE_ID.match(item_id):
        return "exercise"
    return None


def unit_title(repo: ContentRepository, uid: str) -> str:
    if uid in repo.units:
        return repo.units[uid].title
    return repo.unit_plans.get(uid, {}).get("title", uid)


def item_title(repo: ContentRepository, item_id: str) -> str:
    if item_id in repo.lessons:
        return repo.lessons[item_id].title
    if item_id in repo.exercises:
        return repo.exercises[item_id].title
    if item_id in repo.units or item_id in repo.unit_plans:
        return unit_title(repo, item_id)
    if item_id in repo.assessments:
        return repo.assessments[item_id].get("title", item_id)
    if item_id in repo.lesson_plans:
        return repo.lesson_plans[item_id].get("title", item_id)
    if item_id in repo.exercise_plans:
        return repo.exercise_plans[item_id].get("title", item_id)
    for a in repo.program.get("assessments") or []:
        if a.get("id") == item_id:
            return a.get("title", item_id)
    return item_id


def item_available(repo: ContentRepository, item_id: str) -> bool:
    return item_id in repo.units or item_id in repo.lessons or item_id in repo.exercises or item_id in repo.assessments


def prerequisite_refs(repo: ContentRepository, ids) -> list[dict]:
    return [{"id": i, "kind": id_kind(i) or "unit", "title": item_title(repo, i), "available": item_available(repo, i)}
            for i in ids or []]


# ───────────────────────── 문제 ─────────────────────────

def ex_mode(ex: Exercise) -> str:
    return (ex.meta.get("grading") or {}).get("mode", "")


def ex_pass_score(ex: Exercise) -> int:
    return int((ex.meta.get("grading") or {}).get("pass_score", 100))


def ex_rubric(ex: Exercise) -> list[dict]:
    return list((ex.meta.get("grading") or {}).get("rubric") or [])


def exercise_brief(repo: ContentRepository, snap: LearnerSnapshot, eid: str) -> dict:
    ex = repo.exercises.get(eid)
    if ex:
        rec = snap.exercise(eid)
        return {"id": eid, "title": ex.title, "type": ex.meta.get("type", ""), "level": ex.meta.get("level", 1),
                "estimated_minutes": ex.meta.get("estimated_minutes", 0), "grading_mode": ex_mode(ex),
                "available": True, "status": snap.exercise_status(eid), "best_score": rec.best_score}
    plan = repo.exercise_plans.get(eid, {})
    return {"id": eid, "title": plan.get("title", eid), "type": plan.get("type", ""), "level": plan.get("level", 1),
            "estimated_minutes": plan.get("estimated_minutes", 0), "grading_mode": plan.get("grading_mode", ""),
            "available": False, "status": "not_started", "best_score": None}


# ───────────────────────── 단원 ─────────────────────────

def track_unit_ids(repo: ContentRepository, track: str) -> list[str]:
    """트랙의 단원 ID를 교육과정 순서로. 계획에 없는 제작 단원은 뒤에 붙인다."""
    ids = [u["id"] for u in repo.track_units(track)]
    ids += sorted(uid for uid, u in repo.units.items() if u.track == track and uid not in ids)
    return ids


def unit_meta(repo: ContentRepository, uid: str) -> dict:
    """단원 계획(없으면 제작 단원 매니페스트)."""
    plan = repo.unit_plans.get(uid)
    if plan:
        return plan
    unit = repo.units.get(uid)
    if unit:
        return dict(unit.meta, track=unit.track)
    return {}


def unit_track(repo: ContentRepository, uid: str) -> str:
    meta = unit_meta(repo, uid)
    return meta.get("track") or ("java" if uid.startswith("J") else "rust")


def curriculum_order(repo: ContentRepository) -> list[str]:
    """두 트랙을 합친 교육과정 순서: 권장 첫 주차, 트랙(Java 먼저), 트랙 안 순서."""
    entries = []
    for ti, track in enumerate(TRACKS):
        for pos, uid in enumerate(track_unit_ids(repo, track)):
            weeks = unit_meta(repo, uid).get("weeks") or [99]
            entries.append((min(weeks), ti, pos, uid))
    return [e[3] for e in sorted(entries)]


def unit_assessment_ids(repo: ContentRepository, uid: str) -> tuple[str, str]:
    unit = repo.units.get(uid)
    a = (unit.meta.get("assessments") if unit else None) or {}
    return a.get("pre", f"{uid}-PRE"), a.get("post", f"{uid}-POST")


def lesson_ids_for_unit(repo: ContentRepository, uid: str) -> list[str]:
    """제작 매니페스트 순서 + 계획에만 있는 강의 + 그 밖의 제작 강의."""
    ids: list[str] = []
    unit = repo.units.get(uid)
    if unit:
        ids += [l.id for l in repo.unit_lessons(uid)]
    for lesson in unit_meta(repo, uid).get("lessons") or []:
        lid = lesson["id"] if isinstance(lesson, dict) else lesson
        if lid not in ids:
            ids.append(lid)
    return ids


def exercise_ids_for_unit(repo: ContentRepository, uid: str) -> list[str]:
    ids: list[str] = []
    if uid in repo.units:
        ids += [e.id for e in repo.unit_exercises(uid)]
    for eid, plan in repo.exercise_plans.items():
        if plan.get("unit") == uid and eid not in ids:
            ids.append(eid)
    return ids


def unit_progress(repo: ContentRepository, snap: LearnerSnapshot, uid: str) -> dict:
    lessons = repo.unit_lessons(uid)
    exercises = repo.unit_exercises(uid)
    lessons_done = sum(1 for l in lessons if snap.lesson_completed(l.id))
    recs = [snap.exercise(e.id) for e in exercises]
    passed = sum(1 for r in recs if r.passed)
    independent = sum(1 for r in recs if r.independent)
    has_submissions = any(r.attempts > 0 for r in recs)
    pre_id, post_id = unit_assessment_ids(repo, uid)
    post = snap.assessments.get(post_id)
    parts = M.mastery_parts(exercises_total=len(exercises), exercises_passed=passed, independent_solves=independent,
                            has_submissions=has_submissions, post_score=post.last_score if post else None)
    available = uid in repo.units
    if available and (lessons or exercises) and lessons_done == len(lessons) and passed == len(exercises):
        status = "completed"
    elif (any(snap.lesson_touched(l.id) for l in lessons)
          or any(e.id in snap.submitted or e.id in snap.hints for e in exercises)
          or pre_id in snap.assessments or post_id in snap.assessments):
        status = "in_progress"
    else:
        status = "not_started"
    return {"lessons_done": lessons_done, "lessons_total": len(lessons),
            "exercises_passed": passed, "exercises_total": len(exercises),
            "mastery": M.mastery_score(parts), "mastery_parts": parts, "status": status}


def unit_summary(repo: ContentRepository, snap: LearnerSnapshot, uid: str) -> dict:
    meta = unit_meta(repo, uid)
    plan = repo.unit_plans.get(uid, {})
    produced_meta = repo.units[uid].meta if uid in repo.units else {}
    return {
        "id": uid, "track": unit_track(repo, uid), "order": meta.get("order", 0),
        "title": unit_title(repo, uid), "summary": produced_meta.get("summary") or meta.get("summary", ""),
        "prerequisites": list(meta.get("prerequisites") or []),
        "weeks": list(meta.get("weeks") or []),
        "planned_lessons": len(plan.get("lessons") or []) if plan else len(produced_meta.get("lessons") or []),
        "planned_exercises": int(plan.get("exercise_count", 0)) if plan else len(produced_meta.get("exercises") or []),
        "available": uid in repo.units,
        "progress": unit_progress(repo, snap, uid),
    }


def all_unit_ids(repo: ContentRepository) -> list[str]:
    return [uid for t in TRACKS for uid in track_unit_ids(repo, t)]


def unit_status(repo: ContentRepository, snap: LearnerSnapshot, uid: str) -> str:
    if uid not in repo.units:
        return "not_started"
    return unit_progress(repo, snap, uid)["status"]


# ───────────────────────── 추천 ─────────────────────────

def rec_units(repo: ContentRepository, snap: LearnerSnapshot) -> list[M.RecUnit]:
    units = []
    for uid in curriculum_order(repo):
        ru = M.RecUnit(id=uid, track=unit_track(repo, uid), title=unit_title(repo, uid), available=uid in repo.units)
        if ru.available:
            exercises = {e.id: e for e in repo.unit_exercises(uid)}
            added: set[str] = set()
            for lesson in repo.unit_lessons(uid):
                ru.items.append(M.RecItem("lesson", lesson.id, lesson.title, snap.lesson_completed(lesson.id)))
                for eid in lesson.meta.get("related_exercises") or []:
                    if eid in exercises and eid not in added:
                        added.add(eid)
                        ru.items.append(M.RecItem("exercise", eid, exercises[eid].title, snap.exercise(eid).passed))
            for eid, ex in exercises.items():
                if eid not in added:
                    ru.items.append(M.RecItem("exercise", eid, ex.title, snap.exercise(eid).passed))
            _, post_id = unit_assessment_ids(repo, uid)
            if post_id in repo.assessments:
                ru.items.append(M.RecItem("assessment", post_id, repo.assessments[post_id].get("title", post_id),
                                          post_id in snap.assessments))
        units.append(ru)
    return units


DIAGNOSTIC_ID = "DIAG-JAVA"


def recommendation(repo: ContentRepository, snap: LearnerSnapshot) -> dict:
    diag_records = {aid: rec for aid, rec in snap.assessments.items() if rec.kind == "diagnostic"}
    start_units: dict[str, tuple[str, str]] = {}
    for aid, rec in diag_records.items():
        reco = (rec.last_result or {}).get("recommendation") or {}
        track, start = reco.get("track"), reco.get("start_unit")
        if track and start and (track not in start_units or (rec.last_attempt_at or "") > start_units[track][1]):
            start_units[track] = (start, rec.last_attempt_at or "")
    diagnostic = None
    if DIAGNOSTIC_ID in repo.assessments:
        diagnostic = (DIAGNOSTIC_ID, repo.assessments[DIAGNOSTIC_ID].get("title", DIAGNOSTIC_ID))
    return M.recommend(rec_units(repo, snap), diagnostic_done=bool(diag_records), diagnostic=diagnostic,
                       start_units={t: s for t, (s, _) in start_units.items()})


# ───────────────────────── 콘텐츠 통계 ─────────────────────────

def content_stats(repo: ContentRepository) -> dict:
    return {
        "units_available": len(repo.units),
        "units_planned": len(repo.unit_plans),
        "lessons": len(repo.lessons),
        "exercises": len(repo.exercises),
        "exercises_planned": len(repo.exercise_plans),
        "load_errors": len(repo.load_errors),
    }


def lesson_unit_title(repo: ContentRepository, lesson: Lesson) -> str:
    return unit_title(repo, lesson.unit)
