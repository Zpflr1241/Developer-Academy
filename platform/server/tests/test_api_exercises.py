"""문제 조회, 초안, 힌트, 해설, 루브릭, 퀴즈 제출, 제출 이력, 가림 규칙, 오류 응답 (샌드박스 없이)."""
from __future__ import annotations

import copy

import pytest

from conftest import assert_no_secrets
from devacademy.runner import grading

ALL_EXERCISES = ["J99-E01", "J99-E02", "J99-E03", "J99-E04", "J99-E05", "R99-E01", "R99-E02", "R99-E03"]
QUIZ_RIGHT = {"Q1": "A", "Q2": ["A", "C"], "Q3": "33"}
CALC_SOLUTION = ("public class Calc {\n    public static int add(int a, int b) { return a + b; }\n"
                 "    public static int safeDivide(int a, int b) { if (b == 0) throw new IllegalArgumentException(); return a / b; }\n}\n")


# ───────────────────────── 조회와 비밀 미노출 ─────────────────────────

@pytest.mark.parametrize("eid", ALL_EXERCISES)
def test_exercise_detail_has_no_secrets(client, eid):
    r = client.get(f"/api/exercises/{eid}")
    assert r.status_code == 200
    body = r.json()
    # 숨은 테스트 이름·내용, 퀴즈 정답과 해설, 숨은 stdio 입력값이 없어야 한다
    assert_no_secrets(body, "CalcHiddenTest", "음수를 더한다", "2000000000", "기본값 0으로 초기화", "hidden_",
                      "tests/hidden", "MaxFinder.java")
    assert body["hints"]["total"] == 3 and body["hints"]["opened"] == []
    assert body["draft"] is None and body["status"] == "not_started" and body["attempts"] == 0
    assert body["solution_unlocked"] is False


def test_exercise_detail_shapes(client):
    unit = client.get("/api/exercises/J99-E01").json()
    assert unit["grading"]["mode"] == "unit_test" and unit["grading"]["pass_score"] == 100
    assert unit["starter"]["state"] == "incomplete"
    assert unit["starter"]["files"][0]["path"] == "Calc.java"
    assert "UnsupportedOperationException" in unit["starter"]["files"][0]["content"]
    assert [t["kind"] for t in unit["public_tests"]] == ["file"]
    assert unit["public_tests"][0]["path"] == "CalcPublicTest.java" and "addsPositives" in unit["public_tests"][0]["content"]
    assert unit["quiz"] is None and unit["limits"]["memory_mb"] == 512
    assert unit["prev"] is None and unit["next"]["id"] == "J99-E02"
    assert unit["related_lessons"] == [{"id": "J99-L01", "title": "배열과 별칭", "available": True}]

    stdio = client.get("/api/exercises/J99-E02").json()
    assert stdio["starter"] == {"state": "none", "files": [{"path": "Main.java", "content": ""}]}
    assert stdio["public_tests"] == [{"name": "01-basic", "kind": "case", "stdin": "3\n1 2 3\n", "expected": "합계: 6\n"}]

    tq = client.get("/api/exercises/J99-E03").json()
    assert tq["public_tests"] == [] and tq["starter"]["files"][0]["path"] == "MaxFinderTest.java"

    quiz = client.get("/api/exercises/J99-E04").json()
    qs = quiz["quiz"]["questions"]
    assert [q["id"] for q in qs] == ["Q1", "Q2", "Q3"]
    assert all("answer" not in q and "explanation" not in q for q in qs)
    assert qs[0]["options"] == [{"id": "A", "text": "0"}, {"id": "B", "text": "null"}]
    assert quiz["public_tests"] == []

    rust = client.get("/api/exercises/R99-E01").json()
    assert rust["grading"]["static_checks"] == [{"id": "no-clone", "description": "clone을 사용하지 않는다"}]
    assert rust["starter"]["state"] == "compile_error" and rust["language"] == "rust"

    rubric = client.get("/api/exercises/J99-E05").json()
    assert [r["id"] for r in rubric["grading"]["rubric"]] == ["naming", "no-duplication", "small-methods"]


def test_exercise_not_available(client):
    r = client.get("/api/exercises/J99-E06")
    assert r.status_code == 404 and r.json()["detail"]["code"] == "not_available"


# ───────────────────────── 초안 ─────────────────────────

def test_draft_save_restore_delete(client):
    r = client.put("/api/exercises/J99-E01/draft", json={"files": [{"path": "Calc.java", "content": "// 작성 중"}]})
    assert r.status_code == 200 and r.json()["updated_at"].endswith("Z")
    draft = client.get("/api/exercises/J99-E01").json()["draft"]
    assert draft["files"] == [{"path": "Calc.java", "content": "// 작성 중"}]
    r = client.put("/api/exercises/J99-E01/draft", json={"files": [{"path": "CalcHiddenTest.java", "content": "x"}]})
    assert r.status_code == 400 and r.json()["detail"]["code"] == "bad_request"
    r = client.put("/api/exercises/J99-E01/draft", json={"files": [{"path": "../Calc.java", "content": "x"}]})
    assert r.status_code == 400
    r = client.put("/api/exercises/J99-E01/draft", json={"files": [{"path": "Calc.java", "content": "x" * 300_000}]})
    assert r.status_code == 400
    assert client.put("/api/exercises/J99-E01/draft", json={"files": "nope"}).status_code == 422
    assert client.delete("/api/exercises/J99-E01/draft").json() == {"deleted": True}
    assert client.get("/api/exercises/J99-E01").json()["draft"] is None


# ───────────────────────── 힌트 ─────────────────────────

def test_hints_order_and_record(client):
    r = client.post("/api/exercises/J99-E01/hints/2/open")
    assert r.status_code == 409 and r.json()["detail"]["code"] == "conflict"
    r = client.post("/api/exercises/J99-E01/hints/1/open")
    assert r.status_code == 200
    assert r.json() == {"level": 1, "markdown": "힌트 1\n", "opened": [1], "total": 3}
    r = client.post("/api/exercises/J99-E01/hints/2/open")
    assert r.json()["opened"] == [1, 2]
    again = client.post("/api/exercises/J99-E01/hints/1/open")
    assert again.status_code == 200 and again.json()["markdown"] == "힌트 1\n" and again.json()["opened"] == [1, 2]
    assert client.post("/api/exercises/J99-E01/hints/4/open").status_code == 400
    assert client.post("/api/exercises/J99-E01/hints/0/open").status_code == 400
    hints = client.get("/api/exercises/J99-E01/hints").json()
    assert hints == {"total": 3, "opened": [{"level": 1, "markdown": "힌트 1\n"}, {"level": 2, "markdown": "힌트 2\n"}]}
    assert client.get("/api/exercises/J99-E01").json()["hints"]["opened"] == [1, 2]
    assert client.get("/api/progress").json()["summary"]["hints_opened"] == 2


# ───────────────────────── 해설 ─────────────────────────

def test_solution_locked_then_unlocked(client):
    r = client.get("/api/exercises/J99-E01/solution")
    assert r.status_code == 403 and r.json()["detail"]["code"] == "locked"
    assert client.post("/api/exercises/J99-E01/solution/unlock", json={"confirm": False}).status_code == 400
    r = client.post("/api/exercises/J99-E01/solution/unlock", json={"confirm": True})
    assert r.json() == {"solution_unlocked": True}
    sol = client.get("/api/exercises/J99-E01/solution").json()
    assert sol["files"][0]["path"] == "Calc.java" and "return a + b;" in sol["files"][0]["content"]
    assert "SECRET_EXPLANATION" in sol["explanation_markdown"] and "SECRET_WRONG" in sol["wrong_answers_markdown"]
    assert sol["quiz_answers"] is None
    assert {m["id"] for m in sol["mutants"]} == {"M1", "M2"}
    assert client.get("/api/exercises/J99-E01").json()["solution_unlocked"] is True
    # 다른 문제는 여전히 잠겨 있다
    assert client.get("/api/exercises/J99-E02/solution").status_code == 403


def test_quiz_solution_answers(client):
    client.post("/api/exercises/J99-E04/solution/unlock", json={"confirm": True})
    sol = client.get("/api/exercises/J99-E04/solution").json()
    assert sol["files"] == []
    answers = {q["id"]: q for q in sol["quiz_answers"]}
    assert answers["Q2"]["answer"] == ["A", "C"] and answers["Q2"]["given"] is None
    assert "기본값 0" in answers["Q1"]["explanation"]


# ───────────────────────── 퀴즈 제출 ─────────────────────────

def test_quiz_submit_and_history(client):
    wrong = client.post("/api/exercises/J99-E04/submit", json={"answers": {"Q1": "B", "Q2": ["A"], "Q3": " 33 "}})
    assert wrong.status_code == 200
    w = wrong.json()
    assert w["result"] is None and w["quiz"]["status"] == "failed"
    assert w["quiz"]["passed"] == 1 and w["quiz"]["total"] == 3 and w["quiz"]["score"] == 33
    q1 = w["quiz"]["questions"][0]
    assert q1["correct"] is False and q1["given"] == "B" and q1["answer"] == ["A"] and q1["explanation"]
    assert w["status"] == "attempted" and w["first_pass"] is False and w["solution_unlocked"] is False

    right = client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT}).json()
    assert right["quiz"]["status"] == "passed" and right["quiz"]["score"] == 100
    assert right["status"] == "passed" and right["best_score"] == 100 and right["first_pass"] is True
    assert right["solution_unlocked"] is True and right["hints_used"] == 0
    again = client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT}).json()
    assert again["first_pass"] is False

    items = client.get("/api/exercises/J99-E04/submissions").json()["items"]
    assert [i["status"] for i in items] == ["passed", "passed", "failed"]
    assert items[0]["id"] > items[-1]["id"] and set(items[0]) == {"id", "created_at", "status", "score", "passed", "total"}
    sub = client.get(f"/api/submissions/{w['submission_id']}").json()
    assert sub["exercise_id"] == "J99-E04" and sub["answers"]["Q1"] == "B" and sub["result"] is None
    assert sub["quiz"]["score"] == 33 and sub["files"] == []
    detail = client.get("/api/exercises/J99-E04").json()
    assert detail["status"] == "passed" and detail["attempts"] == 3 and detail["best_score"] == 100


def test_quiz_requires_answers(client):
    r = client.post("/api/exercises/J99-E04/submit", json={"files": []})
    assert r.status_code == 400 and r.json()["detail"]["code"] == "bad_request"
    r = client.post("/api/exercises/J99-E04/run", json={"files": []})
    assert r.status_code == 400


# ───────────────────────── 루브릭 ─────────────────────────

def test_rubric_flow(client):
    r = client.put("/api/exercises/J99-E05/rubric", json={"checked": ["naming", "bogus"]})
    assert r.status_code == 400
    first = client.post("/api/exercises/J99-E05/submit", json={"files": [{"path": "DESIGN.md", "content": "# 설계"}]}).json()
    assert first["result"] is None and first["quiz"] is None and first["status"] == "attempted"
    assert first["solution_unlocked"] is True   # 제출 뒤 모범 답안과 비교하며 점검한다
    assert client.get("/api/exercises/J99-E05/solution").status_code == 200
    r = client.put("/api/exercises/J99-E05/rubric", json={"checked": ["naming", "no-duplication", "small-methods"]})
    assert all(item["checked"] for item in r.json()["rubric"])
    second = client.post("/api/exercises/J99-E05/submit", json={}).json()
    assert second["status"] == "passed" and second["best_score"] == 100
    assert client.post("/api/exercises/J99-E05/run", json={"files": []}).status_code == 400
    detail = client.get("/api/exercises/J99-E05").json()
    assert detail["draft"]["files"] == [{"path": "DESIGN.md", "content": "# 설계"}]
    assert [r["checked"] for r in detail["grading"]["rubric"]] == [True, True, True]


# ───────────────────────── 코드 제출 검증 (채점 전 단계) ─────────────────────────

def test_code_submit_validation_errors(client):
    r = client.post("/api/exercises/J99-E01/submit", json={"answers": {"Q1": "A"}})
    assert r.status_code == 400
    r = client.post("/api/exercises/J99-E01/submit", json={"files": [{"path": "Other.java", "content": ""}]})
    assert r.status_code == 400 and "Calc.java" in r.json()["detail"]["message"]
    r = client.post("/api/exercises/J99-E01/run", json={"files": [{"path": "Calc.java", "content": "a"},
                                                                  {"path": "Calc.java", "content": "b"}]})
    assert r.status_code == 400
    assert client.post("/api/exercises/J99-E01/submit", json={"files": [{"path": "Calc.java"}]}).status_code == 422
    assert client.post("/api/exercises/J99-E06/submit", json={"files": []}).status_code == 404


def test_runner_unavailable_returns_503(client, state, monkeypatch):
    monkeypatch.setattr(state.runner, "available", lambda language: (False, "테스트용 차단"))
    files = [{"path": "Calc.java", "content": CALC_SOLUTION}]
    for path in ("/api/exercises/J99-E01/submit", "/api/exercises/J99-E01/run"):
        r = client.post(path, json={"files": files})
        assert r.status_code == 503 and r.json()["detail"]["code"] == "runner_unavailable"
    r = client.post("/api/playground/run", json={"language": "java", "files": [{"path": "Main.java", "content": ""}]})
    assert r.status_code == 503
    r = client.post("/api/examples/J99-L01-X01/run", json={})
    assert r.status_code == 503
    assert client.get("/api/exercises/J99-E01/submissions").json()["items"] == []


# ───────────────────────── 가림 규칙 (가짜 채점 결과로 검사) ─────────────────────────

FAKE_RESULT = {
    "status": "failed", "score": 50, "passed": 2, "total": 4,
    "compile": {"ok": True, "output": "", "stage": None},
    "tests": [
        {"id": "public/CalcPublicTest.addsPositives", "name": "두 양수를 더한다", "group": "public", "status": "passed",
         "message": "", "duration_ms": 3},
        {"id": "public/case1", "name": "01-basic", "group": "public", "status": "failed", "message": "출력이 다르다",
         "duration_ms": 4, "stdin": "3\n1 2 3\n", "expected": "합계: 6\n", "actual": "합계: 5\n"},
        {"id": "hidden/CalcHiddenTest.addsNegatives", "name": "음수를 더한다", "group": "hidden", "status": "failed",
         "message": "expected: <-5> but was: <1> SECRET_HIDDEN", "duration_ms": 5,
         "stdin": "2000000000", "expected": "SECRET_HIDDEN", "actual": "x"},
        {"id": "hidden/CalcHiddenTest.rejectsZeroDivisor", "name": "0으로 나누면 IllegalArgumentException", "group": "hidden",
         "status": "passed", "message": "", "duration_ms": 6},
    ],
    "static_checks": [],
    "mutants": [{"id": "M1", "description": "add가 뺄셈을 한다", "killed": True},
                {"id": "M2", "description": "SECRET_MUTANT 0으로 나눌 때", "killed": False}],
    "message": "", "scope": "all", "duration_ms": 20, "runner": {"mode": "docker", "image": "x"},
}


@pytest.fixture
def fake_grade(state, monkeypatch):
    monkeypatch.setattr(state.runner, "available", lambda language: (True, ""))
    holder = {"result": FAKE_RESULT}

    def fake(bundle, files, *, scope="all", mode=None):
        grading.sanitize_submission(bundle, files)
        r = copy.deepcopy(holder["result"])
        r["scope"] = scope
        return r

    monkeypatch.setattr(grading, "grade", fake)
    return holder


def test_hidden_results_are_redacted_in_response_and_storage(client, fake_grade):
    r = client.post("/api/exercises/J99-E01/submit", json={"files": [{"path": "Calc.java", "content": CALC_SOLUTION}]})
    assert r.status_code == 200
    body = r.json()
    tests = body["result"]["tests"]
    hidden = [t for t in tests if t["group"] == "hidden"]
    assert [(t["id"], t["name"]) for t in hidden] == [("hidden/1", "평가 테스트 1"), ("hidden/2", "평가 테스트 2")]
    assert all(t["message"] == "" for t in hidden)
    assert hidden[0]["stdin"] == hidden[0]["expected"] == hidden[0]["actual"] == ""
    assert [t["status"] for t in hidden] == ["failed", "passed"] and hidden[1]["duration_ms"] == 6
    public = [t for t in tests if t["group"] == "public"]
    assert public[1]["expected"] == "합계: 6\n" and public[1]["actual"] == "합계: 5\n"
    assert body["result"]["mutants"] == [{"id": "M1", "description": "add가 뺄셈을 한다", "killed": True},
                                         {"id": "M2", "description": None, "killed": False}]
    assert_no_secrets(body, "CalcHiddenTest", "음수를 더한다", "2000000000")
    stored = client.get(f"/api/submissions/{body['submission_id']}").json()
    assert_no_secrets(stored, "CalcHiddenTest", "음수를 더한다", "2000000000")
    assert stored["result"]["tests"][2]["name"] == "평가 테스트 1"
    assert stored["files"] == [{"path": "Calc.java", "content": CALC_SOLUTION}]
    # 제출 내용은 초안으로도 저장된다
    assert client.get("/api/exercises/J99-E01").json()["draft"]["files"][0]["content"] == CALC_SOLUTION


def test_hidden_compile_diagnostics_are_scrubbed(client, fake_grade):
    out = ("tests/public/CalcPublicTest.java:10: error: cannot find symbol\n        assertEquals(4, Calc.safeDivide(8, 2));\n"
           "                            ^\n  symbol:   method safeDivide(int,int)\n"
           "tests/hidden/CalcHiddenTest.java:9: error: cannot find symbol\n        assertEquals(-5, Calc.add(-2, -3)); SECRET_HIDDEN\n"
           "                          ^\n  symbol:   method add(int,int)\n2 errors")
    fake_grade["result"] = dict(FAKE_RESULT, status="compile_error", score=0, passed=0, total=0, tests=[], mutants=[],
                                compile={"ok": False, "output": out, "stage": "tests"}, message="시그니처 불일치")
    body = client.post("/api/exercises/J99-E01/submit", json={"files": [{"path": "Calc.java", "content": "x"}]}).json()
    output = body["result"]["compile"]["output"]
    assert "CalcPublicTest.java:10" in output and "safeDivide" in output
    assert "CalcHiddenTest" not in output and "SECRET_HIDDEN" not in output and "평가 테스트" in output
    assert body["status"] == "attempted"


def test_internal_error_is_returned_but_not_counted(client, fake_grade):
    fake_grade["result"] = dict(FAKE_RESULT, status="internal_error", score=0, passed=0, total=0, tests=[], mutants=[],
                                message="샌드박스 실패")
    r = client.post("/api/exercises/J99-E01/submit", json={"files": [{"path": "Calc.java", "content": "x"}]})
    assert r.status_code == 200
    body = r.json()
    assert body["result"]["status"] == "internal_error" and body["status"] == "not_started"
    assert body["best_score"] == 0 and body["first_pass"] is False
    items = client.get("/api/exercises/J99-E01/submissions").json()["items"]
    assert len(items) == 1 and items[0]["status"] == "internal_error"
    detail = client.get("/api/exercises/J99-E01").json()
    assert detail["status"] == "not_started" and detail["attempts"] == 0
    # 통과 결과는 반영된다
    fake_grade["result"] = dict(FAKE_RESULT, status="passed", score=100, passed=4, total=4,
                                tests=[dict(t, status="passed") for t in FAKE_RESULT["tests"]])
    ok = client.post("/api/exercises/J99-E01/submit", json={"files": [{"path": "Calc.java", "content": "x"}]}).json()
    assert ok["status"] == "passed" and ok["first_pass"] is True and ok["solution_unlocked"] is True
