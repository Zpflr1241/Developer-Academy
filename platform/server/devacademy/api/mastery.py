"""숙달도, 진단 분류, 학습 추천 규칙 (docs/API.md "진도와 추천", "평가"). 저장소·웹 계층과 무관한 순수 함수."""
from __future__ import annotations

from dataclasses import dataclass, field

WEIGHTS: dict[str, int] = {"practice": 40, "assessment": 25, "independent": 20, "review": 15}
DEFAULT_THRESHOLDS: dict[str, float] = {"mastered": 0.8, "review": 0.5}
CLASS_LABEL = {"mastered": "이미 이해", "review": "복습 필요", "new": "신규 학습"}


# ───────────────────────── 숙달도 ─────────────────────────

def mastery_parts(*, exercises_total: int, exercises_passed: int, independent_solves: int, has_submissions: bool,
                  post_score: float | None, review_ratio: float | None = None) -> dict[str, float | None]:
    """단원 숙달도의 항목별 값(0~1). 미측정 항목은 None."""
    measured_practice = has_submissions and exercises_total > 0
    return {
        "practice": _ratio(exercises_passed, exercises_total) if measured_practice else None,
        "assessment": _clamp(post_score / 100) if post_score is not None else None,
        "independent": _ratio(independent_solves, exercises_total) if measured_practice else None,
        "review": _clamp(review_ratio) if review_ratio is not None else None,
    }


def mastery_score(parts: dict[str, float | None]) -> float | None:
    """mastery = 100 × Σ(w·v) / Σ(w), 측정된 항목만. 측정된 항목이 없으면 None. 소수 첫째 자리로 반올림."""
    measured = {k: v for k, v in parts.items() if k in WEIGHTS and v is not None}
    if not measured:
        return None
    total_weight = sum(WEIGHTS[k] for k in measured)
    return round(100 * sum(WEIGHTS[k] * _clamp(v) for k, v in measured.items()) / total_weight, 1)


def _ratio(a: int, b: int) -> float:
    return round(_clamp(a / b), 4) if b > 0 else 0.0


def _clamp(v: float) -> float:
    return max(0.0, min(1.0, float(v)))


# ───────────────────────── 평가 분류 ─────────────────────────

def classify(ratio: float, thresholds: dict | None = None) -> str:
    """ratio >= mastered → mastered, >= review → review, 그 미만 → new."""
    t = thresholds or DEFAULT_THRESHOLDS
    mastered = float(t.get("mastered", DEFAULT_THRESHOLDS["mastered"]))
    review = float(t.get("review", DEFAULT_THRESHOLDS["review"]))
    if ratio >= mastered:
        return "mastered"
    if ratio >= review:
        return "review"
    return "new"


def per_unit_breakdown(question_results: list[dict], unit_titles: dict[str, str], thresholds: dict | None = None,
                       default_unit: str | None = None) -> list[dict]:
    """문항 채점 결과를 문항의 unit 기준으로 집계한다. unit이 없는 문항은 default_unit(단원 평가의 단원)에 넣는다."""
    agg: dict[str, list[int]] = {}
    for q in question_results:
        unit = q.get("unit") or default_unit
        if not unit:
            continue
        c = agg.setdefault(unit, [0, 0])
        c[0] += 1 if q.get("correct") else 0
        c[1] += 1
    out = []
    for unit, (correct, total) in agg.items():
        ratio = correct / total if total else 0.0
        out.append({"unit": unit, "title": unit_titles.get(unit, unit), "correct": correct, "total": total,
                    "ratio": round(ratio, 4), "classification": classify(ratio, thresholds)})
    return out


def diagnostic_recommendation(track: str, track_units: list[str], per_unit: list[dict], unit_titles: dict[str, str],
                              available_units: set[str]) -> dict:
    """진단 결과로 시작 단원을 정한다.

    해당 트랙의 교육과정 순서에서 mastered가 아닌 첫 단원이 시작 단원이다. 진단이 다루지 않는(문항이 없는) 단원은
    new로 본다. 따라서 대상 단원이 모두 mastered이면 진단 범위 다음 단원이 된다. 트랙의 모든 단원이 mastered이면
    마지막 단원을 돌려준다.
    """
    cls = {p["unit"]: p["classification"] for p in per_unit}
    ratio = {p["unit"]: p["ratio"] for p in per_unit}
    groups: dict[str, list[str]] = {"mastered": [], "review": [], "new": []}
    for p in per_unit:
        groups[p["classification"]].append(p["unit"])
    start = None
    for uid in track_units:
        if cls.get(uid, "new") != "mastered":
            start = uid
            break
    if start is None:
        start = track_units[-1] if track_units else (per_unit[-1]["unit"] if per_unit else "")
        reason = "진단한 모든 단원을 이미 이해한 것으로 나타났다. 마지막 단원으로 마무리 학습을 권한다."
    elif start in cls:
        reason = (f"{start} {unit_titles.get(start, '')} 단원의 정답률이 {round(ratio[start] * 100)}%로 "
                  f"{CLASS_LABEL[cls[start]]} 단계다. 앞선 단원은 이미 이해한 것으로 나타났다.").replace("  ", " ")
        if start == track_units[0]:
            reason = (f"첫 단원 {start} {unit_titles.get(start, '')}의 정답률이 {round(ratio[start] * 100)}%로 "
                      f"{CLASS_LABEL[cls[start]]} 단계라 처음부터 학습한다.").replace("  ", " ")
    else:
        later = track_units[track_units.index(start) + 1:]
        if per_unit and all(c == "mastered" for c in cls.values()) and not any(u in cls for u in later):
            reason = f"진단 범위의 단원을 모두 이해한 것으로 나타나 다음 단원 {start}부터 시작한다."
        else:
            reason = f"{start} 단원은 진단 문항이 없어 신규 학습 단원으로 보고 여기서 시작한다."
    if start and start not in available_units:
        reason += " 이 단원의 콘텐츠는 아직 제작 중이다."
    return {
        "track": track, "start_unit": start, "start_unit_title": unit_titles.get(start, start),
        "start_unit_available": start in available_units,
        "mastered": groups["mastered"], "review": groups["review"], "new": groups["new"],
        "reason": reason,
    }


# ───────────────────────── 학습 추천 ─────────────────────────

@dataclass
class RecItem:
    kind: str      # lesson | exercise | assessment
    id: str
    title: str
    done: bool


@dataclass
class RecUnit:
    id: str
    track: str
    title: str
    available: bool
    items: list[RecItem] = field(default_factory=list)

    def next_item(self) -> RecItem | None:
        return next((i for i in self.items if not i.done), None)

    def complete(self) -> bool:
        return self.available and self.next_item() is None


KIND_REASON = {
    "lesson": "아직 완료하지 않은 첫 강의다.",
    "exercise": "앞선 강의와 관련된 문제 중 아직 통과하지 않은 문제다.",
    "assessment": "단원의 강의와 문제를 마쳤으니 학습 후 평가로 숙달도를 확인한다.",
}


def recommend(units: list[RecUnit], *, diagnostic_done: bool, diagnostic: tuple[str, str] | None,
              start_units: dict[str, str]) -> dict:
    """다음 학습 항목 하나를 권한다.

    units: 교육과정 순서로 정렬된 전체 단원(계획만 있는 단원 포함).
    diagnostic: 권할 진단 평가 (ID, 제목). 제작되지 않았으면 None.
    start_units: 트랙 → 진단이 정한 시작 단원.
    """
    if not diagnostic_done and diagnostic is not None:
        return {"kind": "diagnostic", "id": diagnostic[0], "title": diagnostic[1], "unit": None,
                "reason": "진단 평가 기록이 없다. 진단 결과로 이미 아는 단원과 시작 단원을 정한다."}

    track_index: dict[str, dict[str, int]] = {}
    for u in units:
        idx = track_index.setdefault(u.track, {})
        idx[u.id] = len(idx)

    def after_start(u: RecUnit) -> bool:
        start = start_units.get(u.track)
        if not start or start not in track_index.get(u.track, {}):
            return True
        return track_index[u.track][u.id] >= track_index[u.track][start]

    candidates = [u for u in units if after_start(u)]
    target = next((u for u in candidates if not u.complete() and (not u.available or u.items)), None)
    prefix = "진단 결과의 시작 단원부터 " if start_units else "교육과정 순서상 "
    if target is None:
        return {"kind": "none", "id": None, "title": "추천할 학습 항목이 없다", "unit": None,
                "reason": "제작된 학습 항목을 모두 마쳤다."}
    if target.available:
        item = target.next_item()
        return {"kind": item.kind, "id": item.id, "title": item.title, "unit": target.id,
                "reason": f"{prefix}{target.id} {target.title} 단원을 학습할 차례다. {KIND_REASON[item.kind]}"}
    # 권할 단원이 아직 제작되지 않았다: 제작된 단원 중 가장 앞선 미완료 항목
    produced = [u for u in candidates if u.available and not u.complete()]
    produced += [u for u in units if u.available and not u.complete() and u not in produced]
    note = f"권장 단원 {target.id} {target.title}의 콘텐츠가 아직 제작되지 않았다."
    if not produced:
        return {"kind": "none", "id": None, "title": "추천할 학습 항목이 없다", "unit": None,
                "reason": note + " 제작된 학습 항목은 모두 마쳤다."}
    u = produced[0]
    item = u.next_item()
    return {"kind": item.kind, "id": item.id, "title": item.title, "unit": u.id,
            "reason": f"{note} 대신 제작된 단원 중 교육과정 순서상 가장 앞선 {u.id} {u.title} 단원의 미완료 항목을 권한다."}
