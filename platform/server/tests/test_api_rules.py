"""숙달도·진단 분류·추천 규칙(순수 함수)과 가림 도우미의 단위 테스트."""
from __future__ import annotations

import pytest

from devacademy.api import mastery as M
from devacademy.api.redact import redact_grade_result, scrub_hidden_diagnostics


# ───────────────────────── 숙달도 ─────────────────────────

def test_mastery_none_when_nothing_measured():
    parts = M.mastery_parts(exercises_total=5, exercises_passed=0, independent_solves=0, has_submissions=False, post_score=None)
    assert parts == {"practice": None, "assessment": None, "independent": None, "review": None}
    assert M.mastery_score(parts) is None


def test_mastery_reweights_unmeasured_parts():
    # 실습만 측정: practice 0.5, independent 0.25 → 100·(40·0.5 + 20·0.25)/60
    parts = M.mastery_parts(exercises_total=4, exercises_passed=2, independent_solves=1, has_submissions=True, post_score=None)
    assert parts["practice"] == 0.5 and parts["independent"] == 0.25 and parts["assessment"] is None
    assert M.mastery_score(parts) == round(100 * (20 + 5) / 60, 1)


def test_mastery_assessment_only():
    parts = M.mastery_parts(exercises_total=4, exercises_passed=0, independent_solves=0, has_submissions=False, post_score=70)
    assert parts == {"practice": None, "assessment": 0.7, "independent": None, "review": None}
    assert M.mastery_score(parts) == 70.0


def test_mastery_all_parts_including_review():
    parts = M.mastery_parts(exercises_total=2, exercises_passed=2, independent_solves=2, has_submissions=True,
                            post_score=100, review_ratio=1.0)
    assert M.mastery_score(parts) == 100.0
    parts = M.mastery_parts(exercises_total=2, exercises_passed=1, independent_solves=0, has_submissions=True,
                            post_score=40, review_ratio=0.5)
    # (40·0.5 + 25·0.4 + 20·0 + 15·0.5) / 100
    assert M.mastery_score(parts) == 37.5


def test_mastery_zero_measured_is_zero_not_none():
    parts = M.mastery_parts(exercises_total=3, exercises_passed=0, independent_solves=0, has_submissions=True, post_score=0)
    assert M.mastery_score(parts) == 0.0


def test_mastery_without_produced_exercises():
    parts = M.mastery_parts(exercises_total=0, exercises_passed=0, independent_solves=0, has_submissions=True, post_score=None)
    assert parts["practice"] is None and M.mastery_score(parts) is None


# ───────────────────────── 분류 ─────────────────────────

@pytest.mark.parametrize("ratio,expected", [(1.0, "mastered"), (0.8, "mastered"), (0.7999, "review"), (0.5, "review"),
                                            (0.4999, "new"), (0.0, "new")])
def test_classify_default_thresholds(ratio, expected):
    assert M.classify(ratio) == expected


def test_classify_custom_thresholds():
    t = {"mastered": 0.9, "review": 0.6}
    assert M.classify(0.9, t) == "mastered"
    assert M.classify(0.89, t) == "review"
    assert M.classify(0.6, t) == "review"
    assert M.classify(0.59, t) == "new"


def test_per_unit_breakdown_groups_by_question_unit():
    results = [{"id": "1", "correct": True, "unit": "J01"}, {"id": "2", "correct": False, "unit": "J01"},
               {"id": "3", "correct": True, "unit": "J02"}, {"id": "4", "correct": True, "unit": None}]
    out = M.per_unit_breakdown(results, {"J01": "하나", "J02": "둘"}, None, default_unit="J03")
    assert out == [
        {"unit": "J01", "title": "하나", "correct": 1, "total": 2, "ratio": 0.5, "classification": "review"},
        {"unit": "J02", "title": "둘", "correct": 1, "total": 1, "ratio": 1.0, "classification": "mastered"},
        {"unit": "J03", "title": "J03", "correct": 1, "total": 1, "ratio": 1.0, "classification": "mastered"},
    ]


# ───────────────────────── 진단 시작 단원 ─────────────────────────

TRACK = ["J01", "J02", "J03", "J04", "J05"]
TITLES = {u: f"단원{u[1:]}" for u in TRACK}


def _pu(**cls):
    return [{"unit": u, "classification": c, "ratio": {"mastered": 0.9, "review": 0.6, "new": 0.2}[c]} for u, c in cls.items()]


def test_start_unit_is_first_non_mastered():
    rec = M.diagnostic_recommendation("java", TRACK, _pu(J01="mastered", J02="review", J03="mastered"), TITLES, set(TRACK))
    assert rec["start_unit"] == "J02" and rec["start_unit_available"] is True
    assert rec["mastered"] == ["J01", "J03"] and rec["review"] == ["J02"] and rec["new"] == []


def test_start_unit_first_unit_new():
    rec = M.diagnostic_recommendation("java", TRACK, _pu(J01="new", J02="mastered"), TITLES, set(TRACK))
    assert rec["start_unit"] == "J01" and rec["new"] == ["J01"]


def test_uncovered_unit_counts_as_new():
    # J02는 진단 문항이 없다 → new → 시작 단원
    rec = M.diagnostic_recommendation("java", TRACK, _pu(J01="mastered", J03="mastered"), TITLES, set(TRACK))
    assert rec["start_unit"] == "J02" and "진단 문항이 없어" in rec["reason"]


def test_all_covered_mastered_moves_to_next_unit_after_range():
    rec = M.diagnostic_recommendation("java", TRACK, _pu(J01="mastered", J02="mastered", J03="mastered"), TITLES, {"J01"})
    assert rec["start_unit"] == "J04" and rec["start_unit_available"] is False
    assert "제작 중" in rec["reason"]


def test_whole_track_mastered_returns_last_unit():
    rec = M.diagnostic_recommendation("java", TRACK, _pu(**{u: "mastered" for u in TRACK}), TITLES, set(TRACK))
    assert rec["start_unit"] == "J05"


# ───────────────────────── 학습 추천 ─────────────────────────

def _u(uid, available=True, done=(), items=("L1", "E1", "POST"), track="java"):
    kinds = {"L": "lesson", "E": "exercise", "P": "assessment"}
    return M.RecUnit(id=uid, track=track, title=f"{uid} 제목", available=available,
                     items=[M.RecItem(kinds[i[0]], f"{uid}-{i}", f"{uid}-{i} 제목", i in done) for i in items] if available else [])


def test_recommend_diagnostic_first():
    rec = M.recommend([_u("J01")], diagnostic_done=False, diagnostic=("DIAG-JAVA", "진단"), start_units={})
    assert rec["kind"] == "diagnostic" and rec["id"] == "DIAG-JAVA" and rec["unit"] is None


def test_recommend_skips_diagnostic_when_not_produced():
    rec = M.recommend([_u("J01")], diagnostic_done=False, diagnostic=None, start_units={})
    assert (rec["kind"], rec["id"]) == ("lesson", "J01-L1")


def test_recommend_item_order_lesson_exercise_assessment():
    units = [_u("J01", done=("L1",))]
    assert M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={})["id"] == "J01-E1"
    units = [_u("J01", done=("L1", "E1"))]
    rec = M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={})
    assert (rec["kind"], rec["id"]) == ("assessment", "J01-POST")
    units = [_u("J01", done=("L1", "E1", "POST")), _u("J02")]
    assert M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={})["unit"] == "J02"


def test_recommend_starts_from_diagnostic_start_unit():
    units = [_u("J01"), _u("J02"), _u("R01", track="rust")]
    rec = M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={"java": "J02"})
    assert rec["id"] == "J02-L1" and "진단" in rec["reason"]


def test_recommend_falls_back_when_target_unit_not_produced():
    units = [_u("J01", available=False), _u("J02"), _u("J03")]
    rec = M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={})
    assert (rec["id"], rec["unit"]) == ("J02-L1", "J02")
    assert "J01" in rec["reason"] and "제작되지 않았" in rec["reason"]


def test_recommend_fallback_prefers_units_after_start_then_any_produced():
    units = [_u("J01"), _u("J02", available=False)]
    # 시작 단원 J02가 미제작이고 그 뒤에 제작된 단원이 없으면 앞선 제작 단원의 미완료 항목
    rec = M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={"java": "J02"})
    assert rec["id"] == "J01-L1"


def test_recommend_none_when_everything_done():
    units = [_u("J01", done=("L1", "E1", "POST"))]
    assert M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={})["kind"] == "none"
    units = [_u("J01", done=("L1", "E1", "POST")), _u("J02", available=False)]
    rec = M.recommend(units, diagnostic_done=True, diagnostic=None, start_units={})
    assert rec["kind"] == "none" and rec["id"] is None and "제작되지 않았" in rec["reason"]


# ───────────────────────── 가림 도우미 ─────────────────────────

def test_scrub_rust_hidden_diagnostics():
    out = ("error[E0425]: cannot find function `shout2` in crate `exercise`\n --> tests/public_basic.rs:3:5\n  |\n\n"
           "error[E0425]: cannot find function `shout2` in crate `exercise`\n --> tests/hidden_edge.rs:7:5\n"
           "  |\n7 |     assert_eq!(shout2(String::new()), \"0\"); // 비밀\n\n"
           "error: could not compile `exercise` (test \"public_basic\") due to 1 previous error")
    scrubbed = scrub_hidden_diagnostics(out)
    assert "tests/public_basic.rs:3:5" in scrubbed and "hidden_edge.rs" not in scrubbed and "비밀" not in scrubbed
    assert scrubbed.count("평가 테스트") == 1 and "could not compile" in scrubbed


def test_redact_leaves_input_untouched():
    src = {"tests": [{"id": "hidden/x", "name": "n", "group": "hidden", "message": "m", "status": "passed", "duration_ms": 1}],
           "mutants": [], "compile": {"ok": True, "output": "", "stage": None}, "message": ""}
    out = redact_grade_result(src)
    assert out["tests"][0]["name"] == "평가 테스트 1" and src["tests"][0]["name"] == "n"
    assert redact_grade_result(None) is None
