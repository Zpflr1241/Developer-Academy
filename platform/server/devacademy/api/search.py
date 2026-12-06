"""메모리 내 부분 문자열 검색 (docs/API.md GET /api/search).

검색 대상: 강의 제목·요약·본문(예제 소스를 펼친 텍스트), 문제 제목·명세, 단원 제목·요약·목표.
해설, 모범 답안, 평가 테스트는 색인하지 않는다. 계획만 있는 강의·문제·단원은 계획의 제목·요약으로 색인한다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from ..content.repository import ContentRepository

FIELD_WEIGHTS = {"title": 10.0, "summary": 4.0, "body": 1.0}
BODY_HITS_CAP = 5
SNIPPET_RADIUS = 60


@dataclass
class Doc:
    kind: str
    id: str
    title: str
    unit: str
    unit_title: str
    available: bool
    fields: dict[str, str]        # 원문
    lowered: dict[str, str]       # 소문자 변환본


def _doc(kind, id_, title, unit, unit_title, available, title_text, summary, body) -> Doc:
    fields = {"title": title_text or "", "summary": summary or "", "body": body or ""}
    return Doc(kind, id_, title, unit, unit_title, available, fields, {k: v.lower() for k, v in fields.items()})


class SearchIndex:
    def __init__(self, repo: ContentRepository):
        self.docs: list[Doc] = []
        unit_title = {uid: p.get("title", uid) for uid, p in repo.unit_plans.items()}
        unit_title.update({uid: u.title for uid, u in repo.units.items()})
        # 단원
        for uid in list(repo.unit_plans) + [u for u in repo.units if u not in repo.unit_plans]:
            unit = repo.units.get(uid)
            meta = unit.meta if unit else repo.unit_plans[uid]
            objectives = "\n".join(str(o) for o in meta.get("objectives") or [])
            self.docs.append(_doc("unit", uid, unit_title.get(uid, uid), uid, unit_title.get(uid, uid), unit is not None,
                                  meta.get("title", uid), meta.get("summary", ""), objectives))
        # 강의
        for lid, lesson in repo.lessons.items():
            try:
                body = repo.render_lesson_body(lesson)
            except Exception:  # 예제 파일 문제로 펼치지 못해도 본문은 색인한다
                body = lesson.body
            self.docs.append(_doc("lesson", lid, lesson.title, lesson.unit, unit_title.get(lesson.unit, lesson.unit), True,
                                  lesson.title, str(lesson.meta.get("summary", "")), body))
        for lid, plan in repo.lesson_plans.items():
            if lid not in repo.lessons:
                self.docs.append(_doc("lesson", lid, plan.get("title", lid), plan["unit"], unit_title.get(plan["unit"], plan["unit"]),
                                      False, plan.get("title", lid), plan.get("summary", ""), ""))
        # 문제
        for eid, ex in repo.exercises.items():
            try:
                statement = ex.statement()
            except Exception:
                statement = ""
            objectives = "\n".join(str(o) for o in ex.meta.get("objectives") or [])
            self.docs.append(_doc("exercise", eid, ex.title, ex.unit, unit_title.get(ex.unit, ex.unit), True,
                                  ex.title, objectives, statement))
        for eid, plan in repo.exercise_plans.items():
            if eid not in repo.exercises:
                unit = plan.get("unit", "")
                self.docs.append(_doc("exercise", eid, plan.get("title", eid), unit, unit_title.get(unit, unit), False,
                                      plan.get("title", eid), plan.get("objective", ""), ""))

    def search(self, query: str, limit: int = 20) -> dict:
        q = (query or "").strip()
        terms = [t.lower() for t in q.split() if t]
        if not terms:
            return {"query": q, "total": 0, "results": []}
        hits = []
        for doc in self.docs:
            score = 0.0
            ok = True
            for term in terms:
                term_score = 0.0
                for name, weight in FIELD_WEIGHTS.items():
                    count = doc.lowered[name].count(term)
                    if count:
                        term_score += weight * (min(count, BODY_HITS_CAP) if name == "body" else 1)
                if term_score == 0:
                    ok = False
                    break
                score += term_score
            if ok:
                if doc.available:
                    score += 0.5
                hits.append((score, doc))
        kind_order = {"unit": 0, "lesson": 1, "exercise": 2}
        hits.sort(key=lambda h: (-h[0], not h[1].available, kind_order[h[1].kind], h[1].id))
        results = [{"kind": d.kind, "id": d.id, "title": d.title, "unit": d.unit, "unit_title": d.unit_title,
                    "snippet": _snippet(d, terms), "available": d.available, "score": round(s, 2)}
                   for s, d in hits[:max(0, limit)]]
        return {"query": q, "total": len(hits), "results": results}


def _snippet(doc: Doc, terms: list[str]) -> str:
    for name in ("body", "summary", "title"):
        low = doc.lowered[name]
        positions = [low.find(t) for t in terms if low.find(t) >= 0]
        if positions:
            pos = min(positions)
            text = doc.fields[name]
            start = max(0, pos - SNIPPET_RADIUS)
            end = min(len(text), pos + SNIPPET_RADIUS * 2)
            piece = re.sub(r"\s+", " ", text[start:end]).strip()
            return ("…" if start > 0 else "") + piece + ("…" if end < len(text) else "")
    return re.sub(r"\s+", " ", doc.fields["summary"])[:SNIPPET_RADIUS * 3]
