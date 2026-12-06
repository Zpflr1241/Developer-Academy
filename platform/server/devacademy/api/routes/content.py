"""상태, 교육과정, 단원, 강의, 검색, 콘텐츠 다시 읽기."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from ..deps import get_state
from ..errors import not_available, not_found
from ..schemas import CompleteBody
from ..state import AppState
from .. import views as V

router = APIRouter(prefix="/api")


@router.get("/health")
def health(state: AppState = Depends(get_state)) -> dict:
    runner = dict(state.runner.health())
    runner.setdefault("images", {})
    return {"status": "ok", "version": state.version, "runner": runner, "content": V.content_stats(state.repo)}


@router.post("/admin/reload-content")
def reload_content(state: AppState = Depends(get_state)) -> dict:
    fresh = state.reload_content()
    return V.content_stats(fresh.repo)


@router.get("/curriculum")
def curriculum(state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    snap = state.store.snapshot()
    program = repo.program or {}
    tracks = []
    edges = []
    for track in V.TRACKS:
        doc = repo.tracks.get(track) or {}
        ids = V.track_unit_ids(repo, track)
        if not ids and not doc:
            continue
        tracks.append({"id": track, "title": doc.get("title", track), "description": doc.get("description", ""),
                       "units": [V.unit_summary(repo, snap, uid) for uid in ids]})
        for uid in ids:
            for pre in V.unit_meta(repo, uid).get("prerequisites") or []:
                edges.append({"from": pre, "to": uid})
    root = repo.root
    projects = [{"id": p.get("id"), "track": p.get("track"), "title": p.get("title", ""), "summary": p.get("summary", ""),
                 "prerequisites": list(p.get("prerequisites") or []), "level": p.get("level", 1),
                 "design_first": bool(p.get("design_first", False)),
                 "available": bool(p.get("id")) and (root / "projects" / str(p.get("id"))).is_dir()}
                for p in program.get("projects") or []]
    assessments = [{"id": a.get("id"), "kind": a.get("kind"), "track": a.get("track"), "title": a.get("title", ""),
                    "covers": list(a.get("covers") or []), "available": a.get("id") in repo.assessments}
                   for a in program.get("assessments") or []]
    supplements = [{"id": s.get("id"), "title": s.get("title", ""), "summary": s.get("summary", ""),
                    "category": s.get("category", ""),
                    "available": bool(s.get("id")) and (root / "supplements" / str(s.get("id"))).is_dir()}
                   for s in program.get("supplements") or []]
    return {
        "title": program.get("title", "Developer Academy"),
        "tracks": tracks,
        "edges": edges,
        "schedule": [{"week": w.get("week"), "focus": w.get("focus", ""), "items": list(w.get("items") or [])}
                     for w in program.get("schedule") or []],
        "projects": projects,
        "assessments": assessments,
        "supplements": supplements,
        "totals": {"exercises_planned": len(repo.exercise_plans), "exercises_available": len(repo.exercises),
                   "lessons_planned": len(repo.lesson_plans), "lessons_available": len(repo.lessons)},
    }


@router.get("/units/{unit_id}")
def get_unit(unit_id: str, state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    if unit_id not in repo.unit_plans and unit_id not in repo.units:
        raise not_found(f"단원을 찾을 수 없다: {unit_id}")
    snap = state.store.snapshot()
    out = V.unit_summary(repo, snap, unit_id)
    meta = V.unit_meta(repo, unit_id)
    produced = repo.units.get(unit_id)
    out["objectives"] = list((produced.meta if produced else meta).get("objectives") or [])

    plan_lessons = [l for l in (meta.get("lessons") or []) if isinstance(l, dict)]
    plan_order = {l["id"]: i + 1 for i, l in enumerate(plan_lessons)}
    plan_by_id = {l["id"]: l for l in plan_lessons}
    lessons = []
    for i, lid in enumerate(V.lesson_ids_for_unit(repo, unit_id)):
        lesson = repo.lessons.get(lid)
        if lesson:
            lm = lesson.meta
            lessons.append({"id": lid, "title": lesson.title, "summary": lm.get("summary", ""),
                            "order": lm.get("order", plan_order.get(lid, i + 1)),
                            "estimated_minutes": lm.get("estimated_minutes"), "available": True,
                            "completed": snap.lesson_completed(lid)})
        else:
            p = plan_by_id.get(lid) or repo.lesson_plans.get(lid, {})
            lessons.append({"id": lid, "title": p.get("title", lid), "summary": p.get("summary", ""),
                            "order": plan_order.get(lid, i + 1), "estimated_minutes": None, "available": False,
                            "completed": False})
    out["lessons"] = lessons
    out["exercises"] = [V.exercise_brief(repo, snap, eid) for eid in V.exercise_ids_for_unit(repo, unit_id)]
    pre_id, post_id = V.unit_assessment_ids(repo, unit_id)
    out["assessments"] = []
    for aid, kind, default_title in ((pre_id, "unit_pre", "사전 진단"), (post_id, "unit_post", "학습 후 평가")):
        doc = repo.assessments.get(aid)
        rec = snap.assessments.get(aid)
        out["assessments"].append({"id": aid, "kind": kind,
                                   "title": doc.get("title", default_title) if doc else f"{V.unit_title(repo, unit_id)} {default_title}",
                                   "available": doc is not None, "last_score": rec.last_score if rec else None})
    out["prerequisite_units"] = [{"id": p, "title": V.unit_title(repo, p), "available": p in repo.units,
                                  "status": V.unit_status(repo, snap, p)} for p in out["prerequisites"]]
    out["next_units"] = [{"id": uid, "title": V.unit_title(repo, uid)} for uid in V.all_unit_ids(repo)
                         if unit_id in (V.unit_meta(repo, uid).get("prerequisites") or [])]
    return out


@router.get("/lessons/{lesson_id}")
def get_lesson(lesson_id: str, state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    lesson = repo.lessons.get(lesson_id)
    if lesson is None:
        if lesson_id in repo.lesson_plans:
            raise not_available(f"아직 제작되지 않은 강의다: {lesson_id}")
        raise not_found(f"강의를 찾을 수 없다: {lesson_id}")
    state.store.lesson_view(lesson_id, lesson.unit)
    snap = state.store.snapshot()
    meta = lesson.meta
    siblings = repo.unit_lessons(lesson.unit)
    idx = next((i for i, l in enumerate(siblings) if l.id == lesson_id), -1)
    prev_l = siblings[idx - 1] if idx > 0 else None
    next_l = siblings[idx + 1] if 0 <= idx < len(siblings) - 1 else None
    examples = {}
    for xid, ex in lesson.examples.items():
        xm = ex.meta
        try:
            files = V.dict_to_files(ex.files())
        except OSError:
            files = []
        examples[xid] = {"id": xid, "title": xm.get("title", xid), "kind": xm.get("kind", "runnable"),
                         "language": xm.get("language", ""), "files": files, "stdin": xm.get("stdin", "") or "",
                         "expected": dict(xm.get("expected") or {})}
    row = snap.lessons.get(lesson_id) or {}
    return {
        "id": lesson.id, "unit": lesson.unit, "unit_title": V.unit_title(repo, lesson.unit), "title": lesson.title,
        "order": meta.get("order", idx + 1), "summary": meta.get("summary", ""),
        "objectives": list(meta.get("objectives") or []), "estimated_minutes": meta.get("estimated_minutes", 0),
        "prerequisites": V.prerequisite_refs(repo, meta.get("prerequisites")),
        "related_exercises": [{"id": eid, "title": V.item_title(repo, eid), "available": eid in repo.exercises,
                               "status": snap.exercise_status(eid)} for eid in meta.get("related_exercises") or []],
        "references": [{"title": r.get("title", ""), "url": r.get("url", "")} for r in meta.get("references") or []],
        "body_markdown": lesson.body,
        "examples": examples,
        "prev": {"id": prev_l.id, "title": prev_l.title} if prev_l else None,
        "next": {"id": next_l.id, "title": next_l.title} if next_l else None,
        "completed": bool(row.get("completed")), "completed_at": row.get("completed_at"),
    }


@router.post("/lessons/{lesson_id}/complete")
def complete_lesson(lesson_id: str, body: CompleteBody, state: AppState = Depends(get_state)) -> dict:
    repo = state.repo
    lesson = repo.lessons.get(lesson_id)
    if lesson is None:
        if lesson_id in repo.lesson_plans:
            raise not_available(f"아직 제작되지 않은 강의다: {lesson_id}")
        raise not_found(f"강의를 찾을 수 없다: {lesson_id}")
    res = state.store.lesson_set_completed(lesson_id, lesson.unit, body.completed)
    return {"id": lesson_id, **res}


@router.get("/search")
def search(q: str = "", limit: int = Query(20, ge=1, le=100), state: AppState = Depends(get_state)) -> dict:
    return state.content.search.search(q, limit)
