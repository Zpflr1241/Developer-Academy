"""실제 샌드박스로 실행·채점하는 API 시나리오.

Docker 방식에서는 채점 한 번에 수 초가 걸리므로 호출 수를 줄였다(전체 약 16회).
"""
from __future__ import annotations

from conftest import FIXTURES, assert_no_secrets, files_of

EX = FIXTURES / "exercises"
HIDDEN_WORDS = ("CalcHiddenTest", "음수를 더한다", "addsNegatives", "rejectsZeroDivisor", "2000000000", "4000000000")


def _submit(client, eid, files):
    r = client.post(f"/api/exercises/{eid}/submit", json={"files": files})
    assert r.status_code == 200, r.text
    return r.json()


def test_java_unit_test_run_and_submit(client, sandbox):
    solution = files_of(EX / "java-unit" / "solution")
    starter = files_of(EX / "java-unit" / "starter")

    run = client.post("/api/exercises/J99-E01/run", json={"files": solution})
    assert run.status_code == 200, run.text
    body = run.json()
    assert body["kind"] == "tests" and body["result"]["scope"] == "public"
    assert body["result"]["status"] == "passed"
    assert {t["group"] for t in body["result"]["tests"]} == {"public"}
    assert client.get("/api/exercises/J99-E01/submissions").json()["items"] == []   # 실행은 기록하지 않는다

    failed = _submit(client, "J99-E01", starter)
    assert failed["result"]["status"] == "failed" and failed["status"] == "attempted"
    hidden = [t for t in failed["result"]["tests"] if t["group"] == "hidden"]
    assert len(hidden) == 2 and {t["name"] for t in hidden} == {"평가 테스트 1", "평가 테스트 2"}
    assert all(t["message"] == "" and t["id"].startswith("hidden/") for t in hidden)
    public_failed = [t for t in failed["result"]["tests"] if t["group"] == "public" and t["status"] != "passed"]
    assert public_failed and public_failed[0]["message"]   # 공개 테스트의 실패 사유는 보인다
    assert_no_secrets(failed, *HIDDEN_WORDS)
    assert failed["solution_unlocked"] is False

    passed = _submit(client, "J99-E01", solution)
    assert passed["result"]["status"] == "passed" and passed["result"]["score"] == 100
    assert passed["status"] == "passed" and passed["first_pass"] is True and passed["best_score"] == 100
    assert passed["solution_unlocked"] is True
    assert_no_secrets(passed, *HIDDEN_WORDS)
    stored = client.get(f"/api/submissions/{passed['submission_id']}").json()
    assert_no_secrets(stored["result"], *HIDDEN_WORDS)
    items = client.get("/api/exercises/J99-E01/submissions").json()["items"]
    assert [i["status"] for i in items] == ["passed", "failed"]


def test_java_tests_stage_compile_error_hides_hidden_sources(client, sandbox):
    only_add = "public class Calc {\n    public static int add(int a, int b) { return a + b; }\n}\n"
    body = _submit(client, "J99-E01", [{"path": "Calc.java", "content": only_add}])
    result = body["result"]
    assert result["status"] == "compile_error" and result["compile"]["stage"] == "tests"
    assert "CalcPublicTest" in result["compile"]["output"]
    assert_no_secrets(body, *HIDDEN_WORDS)


def test_java_stdio_run_and_submit(client, sandbox):
    solution = files_of(EX / "java-stdio" / "solution")
    default = client.post("/api/exercises/J99-E02/run", json={"files": solution}).json()
    assert default["kind"] == "program"
    assert default["result"]["status"] == "ok" and default["result"]["stdout"].strip() == "합계: 6"
    custom = client.post("/api/exercises/J99-E02/run", json={"files": solution, "stdin": "2\n5 7\n"}).json()
    assert custom["result"]["stdout"].strip() == "합계: 12"

    body = _submit(client, "J99-E02", solution)
    assert body["result"]["status"] == "passed" and body["status"] == "passed"
    tests = body["result"]["tests"]
    public = [t for t in tests if t["group"] == "public"]
    hidden = [t for t in tests if t["group"] == "hidden"]
    assert public[0]["stdin"] == "3\n1 2 3\n" and public[0]["expected"] == "합계: 6\n" and public[0]["actual"].strip() == "합계: 6"
    assert len(hidden) == 2 and all(t["stdin"] == t["expected"] == t["actual"] == "" for t in hidden)
    assert_no_secrets(body, *HIDDEN_WORDS)


def test_java_test_quality_run_and_submit(client, sandbox):
    starter = files_of(EX / "java-tq" / "starter")
    run = client.post("/api/exercises/J99-E03/run", json={"files": starter}).json()
    assert run["kind"] == "tests" and run["result"]["status"] == "passed" and run["result"]["mutants"] == []

    weak = _submit(client, "J99-E03", starter)
    assert weak["result"]["status"] == "failed"
    killed = {m["id"]: m for m in weak["result"]["mutants"]}
    assert all((m["description"] is None) == (not m["killed"]) for m in killed.values())
    assert any(not m["killed"] for m in killed.values())

    strong = _submit(client, "J99-E03", files_of(EX / "java-tq" / "solution"))
    assert strong["result"]["status"] == "passed" and strong["status"] == "passed"
    assert all(m["killed"] and m["description"] for m in strong["result"]["mutants"])
    assert_no_secrets(strong)


def test_rust_unit_compile_error_then_pass(client, sandbox):
    starter = files_of(EX / "rust-unit" / "starter")
    broken = _submit(client, "R99-E01", starter)
    assert broken["result"]["status"] == "compile_error" and broken["result"]["compile"]["stage"] == "source"
    assert "E0382" in broken["result"]["compile"]["output"]
    assert broken["status"] == "attempted"

    ok = _submit(client, "R99-E01", files_of(EX / "rust-unit" / "solution"))
    assert ok["result"]["status"] == "passed", ok["result"]
    assert [c["passed"] for c in ok["result"]["static_checks"]] == [True]
    assert_no_secrets(ok, "hidden_edge", "tests/hidden")


def test_rust_stdio_run(client, sandbox):
    run = client.post("/api/exercises/R99-E02/run", json={"files": files_of(EX / "rust-stdio" / "solution")}).json()
    assert run["kind"] == "program" and run["result"]["status"] == "ok" and run["result"]["stdout"].strip() == "6"


def test_playground_and_examples(client, sandbox):
    java = client.post("/api/playground/run", json={
        "language": "java", "stdin": "세계\n",
        "files": [{"path": "Main.java", "content": "import java.util.Scanner;\npublic class Main { public static void main(String[] a) {"
                   " System.out.println(\"안녕 \" + new Scanner(System.in).nextLine()); } }\n"}]}).json()
    assert java["status"] == "ok" and java["stdout"].strip() == "안녕 세계"
    rust = client.post("/api/playground/run", json={
        "language": "rust", "files": [{"path": "main.rs", "content": "fn main() { let v: Vec<i32> = vec![1]; println!(\"{}\", v[3]); }\n"}]}).json()
    assert rust["status"] == "runtime_error" and "index out of bounds" in rust["stderr"]

    ex = client.post("/api/examples/J99-L01-X01/run", json={}).json()
    assert ex["matches_expected"] is True and ex["result"]["status"] == "ok"
    assert ex["expected"]["stdout"].startswith("[9, 2, 3]")
    cerr = client.post("/api/examples/J99-L01-X02/run").json()
    assert cerr["result"]["status"] == "compile_error" and cerr["matches_expected"] is True


def test_playground_validation(client):
    r = client.post("/api/playground/run", json={"language": "java", "files": [{"path": "App.java", "content": ""}]})
    assert r.status_code == 400
    r = client.post("/api/playground/run", json={"language": "go", "files": []})
    assert r.status_code == 422
    r = client.post("/api/examples/J99-L09-X01/run", json={})
    assert r.status_code == 404
