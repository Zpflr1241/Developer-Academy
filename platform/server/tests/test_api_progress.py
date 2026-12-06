"""진도·숙달도·추천의 변화, 평가 조회·제출, 진단 평가와 시작점 추천 (샌드박스 없이)."""
from __future__ import annotations

QUIZ_RIGHT = {"Q1": "A", "Q2": ["A", "C"], "Q3": "33"}
POST_ALL_RIGHT = {f"J99-POST-Q0{i}": "A" for i in (1, 2, 3, 4)}


def _diag(correct: int) -> dict:
    return {f"DIAG-JAVA-Q0{i}": ("A" if i <= correct else "B") for i in range(1, 6)}


def _unit(client, uid):
    return next(u for u in client.get("/api/progress").json()["units"] if u["id"] == uid)


def test_progress_initial(client):
    body = client.get("/api/progress").json()
    s = body["summary"]
    assert s == {"lessons_done": 0, "lessons_available": 3, "exercises_passed": 0, "exercises_available": 8,
                 "exercises_planned": 10, "submissions": 0, "hints_opened": 0, "independent_solves": 0,
                 "last_activity_at": None}
    assert [u["id"] for u in body["units"]] == ["J99", "R99"]   # 제작된 단원 (계획만 있는 J98 제외)
    assert body["units"][0]["progress"]["mastery"] is None
    assert body["units"][0]["progress"]["mastery_parts"] == {"practice": None, "assessment": None, "independent": None, "review": None}
    assert body["recent"] == []
    assert body["next"]["kind"] == "diagnostic" and body["next"]["id"] == "DIAG-JAVA"
    assert client.get("/api/recommendation").json() == body["next"]


def test_mastery_and_recommendation_progression(client):
    # 진단: J99 3/5 = 0.6 → review → 시작 단원 J99
    d = client.post("/api/assessments/DIAG-JAVA/submit", json={"answers": _diag(3)}).json()
    assert d["recommendation"]["start_unit"] == "J99"
    rec = client.get("/api/recommendation").json()
    assert rec == {"kind": "lesson", "id": "J99-L01", "title": "배열과 별칭", "unit": "J99", "reason": rec["reason"]}
    assert "진단" in rec["reason"]

    client.post("/api/lessons/J99-L01/complete", json={"completed": True})
    rec = client.get("/api/recommendation").json()
    assert (rec["kind"], rec["id"]) == ("exercise", "J99-E04")   # 완료한 강의의 관련 문제

    # 퀴즈 문제를 힌트 없이 통과: practice 1/5, independent 1/5, 평가 미측정 → 100·(40·0.2+20·0.2)/60 = 20
    client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT})
    unit = _unit(client, "J99")["progress"]
    assert unit["exercises_passed"] == 1 and unit["lessons_done"] == 1 and unit["status"] == "in_progress"
    assert unit["mastery_parts"] == {"practice": 0.2, "assessment": None, "independent": 0.2, "review": None}
    assert unit["mastery"] == 20.0
    rec = client.get("/api/recommendation").json()
    assert (rec["kind"], rec["id"]) == ("exercise", "J99-E01")

    # 단원 학습 후 평가 만점: (8 + 25 + 4) / 85 · 100 = 43.5
    post = client.post("/api/assessments/J99-POST/submit", json={"answers": POST_ALL_RIGHT}).json()
    assert post["score"] == 100 and post["recommendation"] is None
    assert post["per_unit"] == [{"unit": "J99", "title": "검증용 배열 단원", "correct": 4, "total": 4, "ratio": 1.0,
                                 "classification": "mastered"}]
    unit = _unit(client, "J99")["progress"]
    assert unit["mastery_parts"]["assessment"] == 1.0 and unit["mastery"] == 43.5
    detail = client.get("/api/units/J99").json()
    assert detail["progress"]["mastery"] == 43.5
    assert next(a for a in detail["assessments"] if a["id"] == "J99-POST")["last_score"] == 100

    s = client.get("/api/progress").json()
    assert s["summary"]["exercises_passed"] == 1 and s["summary"]["independent_solves"] == 1
    assert s["summary"]["lessons_done"] == 1 and s["summary"]["submissions"] == 1
    assert s["summary"]["last_activity_at"]
    kinds = [r["kind"] for r in s["recent"]]
    assert kinds[:3] == ["assessment", "exercise", "lesson"] and kinds[-1] == "assessment"
    assert s["recent"][1]["title"] == "채점기 검증용 퀴즈"


def test_hint_use_removes_independent_credit(client):
    client.post("/api/exercises/J99-E04/hints/1/open")
    r = client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT}).json()
    assert r["hints_used"] == 1 and r["status"] == "passed"
    unit = _unit(client, "J99")["progress"]
    assert unit["mastery_parts"]["practice"] == 0.2 and unit["mastery_parts"]["independent"] == 0.0
    assert unit["mastery"] == round(100 * 40 * 0.2 / 60, 1)
    assert client.get("/api/progress").json()["summary"]["independent_solves"] == 0


def test_solution_before_pass_removes_independent_credit(client):
    client.post("/api/exercises/J99-E04/solution/unlock", json={"confirm": True})
    client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT})
    assert _unit(client, "J99")["progress"]["mastery_parts"]["independent"] == 0.0


def test_hint_after_pass_keeps_independent_credit(client):
    client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT})
    client.post("/api/exercises/J99-E04/hints/1/open")
    client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT})
    assert _unit(client, "J99")["progress"]["mastery_parts"]["independent"] == 0.2


# ───────────────────────── 평가 ─────────────────────────

def test_assessment_list_and_detail(client):
    items = {a["id"]: a for a in client.get("/api/assessments").json()["items"]}
    assert set(items) == {"J99-POST", "DIAG-JAVA"}
    assert items["DIAG-JAVA"]["kind"] == "diagnostic" and items["DIAG-JAVA"]["questions"] == 5
    assert items["J99-POST"]["unit"] == "J99" and items["J99-POST"]["track"] == "java"
    assert items["J99-POST"]["attempts"] == 0 and items["J99-POST"]["last_score"] is None
    d = client.get("/api/assessments/DIAG-JAVA").json()
    assert d["covers"] == ["J99"] and d["time_limit_minutes"] is None
    assert all("answer" not in q and "explanation" not in q for q in d["questions"])
    assert d["questions"][0]["unit"] == "J99"
    r = client.get("/api/assessments/J-MID1")
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_available"
    r = client.get("/api/assessments/J99-PRE")
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_available"
    assert client.post("/api/assessments/DIAG-JAVA/submit", json={}).status_code == 422


def test_diagnostic_review_start_unit_and_latest(client):
    assert client.get("/api/assessments/DIAG-JAVA/latest").status_code == 404
    r = client.post("/api/assessments/DIAG-JAVA/submit", json={"answers": _diag(3)})
    assert r.status_code == 200
    body = r.json()
    assert body["score"] == 60 and body["passed"] == 3 and body["total"] == 5
    q = body["questions"][3]
    assert q["correct"] is False and q["given"] == "B" and q["answer"] == ["A"] and q["explanation"] and q["unit"] == "J99"
    assert body["per_unit"][0]["classification"] == "review" and body["per_unit"][0]["ratio"] == 0.6
    rec = body["recommendation"]
    assert rec["track"] == "java" and rec["start_unit"] == "J99" and rec["start_unit_available"] is True
    assert rec["review"] == ["J99"] and rec["mastered"] == [] and rec["new"] == []
    assert rec["start_unit_title"] == "검증용 배열 단원" and rec["reason"]
    latest = client.get("/api/assessments/DIAG-JAVA/latest").json()
    assert latest == body
    items = {a["id"]: a for a in client.get("/api/assessments").json()["items"]}
    assert items["DIAG-JAVA"]["attempts"] == 1 and items["DIAG-JAVA"]["last_score"] == 60


def test_diagnostic_new_classification(client):
    body = client.post("/api/assessments/DIAG-JAVA/submit", json={"answers": _diag(2)}).json()   # 0.4 < 0.5
    assert body["per_unit"][0]["classification"] == "new"
    assert body["recommendation"]["new"] == ["J99"] and body["recommendation"]["start_unit"] == "J99"


def test_diagnostic_all_mastered_moves_to_uncovered_unit_and_falls_back(client):
    body = client.post("/api/assessments/DIAG-JAVA/submit", json={"answers": _diag(4)}).json()   # 0.8 → mastered
    rec = body["recommendation"]
    # 진단이 다루지 않는 J98(new)이 시작 단원. 아직 제작되지 않았다
    assert rec["mastered"] == ["J99"] and rec["start_unit"] == "J98" and rec["start_unit_available"] is False
    nxt = client.get("/api/recommendation").json()
    # 시작 단원이 제작되지 않았으므로 제작된 단원 중 교육과정 순서상 가장 앞선 미완료 항목 (J98 이후의 R99)
    assert (nxt["kind"], nxt["id"], nxt["unit"]) == ("lesson", "R99-L01", "R99")
    assert "제작되지 않았" in nxt["reason"]
    # 진단 평가는 다시 권하지 않는다
    assert client.get("/api/progress").json()["next"]["kind"] != "diagnostic"
