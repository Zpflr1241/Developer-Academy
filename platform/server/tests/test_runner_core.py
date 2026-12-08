"""채점기의 순수 로직과 고정 데이터(fixtures) 검증.

고정 데이터는 채점 방식 × 언어 조합마다 하나씩 있으며, 각 문제의 모범 답안·시작 코드·변이를
실제로 실행해 채점기가 기대대로 판정하는지 확인한다.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from devacademy.content.repository import Example, Exercise, load_yaml
from devacademy.runner import grading, toolchains
from devacademy.runner.grading import (ExerciseBundle, SubmissionError, grade, grade_question, grade_quiz,
                                       normalize_output, run_static_checks, sanitize_submission, strip_comments)
from devacademy.runner.sandbox import Limits, SandboxError, _safe_rel, runner_health
from devacademy.runner.verify import verify_example, verify_exercise

FIXTURES = Path(__file__).parent / "fixtures"
EXERCISES = sorted(p.name for p in (FIXTURES / "exercises").iterdir() if p.is_dir())
EXAMPLES = sorted(p.name for p in (FIXTURES / "examples").iterdir() if p.is_dir())


def runner_mode() -> str:
    """Docker를 쓸 수 있으면 실제 채점 환경(docker)으로, 아니면 로컬 실행으로 검증한다."""
    import os
    forced = os.environ.get("DEVACADEMY_RUNNER")
    if forced:
        return forced
    return "docker" if runner_health("docker")["available"] else "local-unsafe"


MODE = runner_mode()


def load_exercise(name: str) -> Exercise:
    d = FIXTURES / "exercises" / name
    meta = load_yaml(d / "exercise.yaml")
    return Exercise(id=meta["id"], unit=meta["unit"], meta=meta, dir=d)


# ───────────── 순수 함수 ─────────────

def test_normalize_output_lines_ignores_trailing_whitespace_and_blank_lines():
    assert normalize_output("a  \r\nb\t\n\n\n") == "a\nb"
    assert normalize_output("a\n\nb\n") == "a\n\nb"  # 중간의 빈 줄은 유지
    assert normalize_output(" a\n") == " a"          # 줄 앞 공백은 유지


def test_normalize_output_tokens():
    assert normalize_output("1   2\n3\n", "tokens") == "1 2 3"


def test_strip_comments_keeps_string_literals():
    src = 'String url = "http://x/*y*/"; // 주석 clone()\n/* 블록\n clone() */ int a = 1; char c = \'/\';'
    out = strip_comments(src)
    assert '"http://x/*y*/"' in out
    assert "clone()" not in out
    assert "int a = 1;" in out and "'/'" in out


def test_static_checks_count_only_code():
    bundle = ExerciseBundle(id="X", language="rust", mode="unit_test", limits=Limits(), editable=["src/lib.rs"],
                            static_checks=[
                                {"id": "clone-budget", "type": "max_count", "pattern": r"\.clone\(\)", "max": 1, "description": "clone 1회 이하"},
                                {"id": "no-unsafe", "type": "forbid_regex", "pattern": r"\bunsafe\b", "description": "unsafe 금지"},
                                {"id": "uses-for", "type": "require_regex", "pattern": r"\bfor\b", "description": "for 사용"},
                            ])
    code = "fn f(v: Vec<String>) { // v.clone() v.clone()\n for s in v { let _t = s.clone(); } }"
    results = {c["id"]: c["passed"] for c in run_static_checks(bundle, {"src/lib.rs": code})}
    assert results == {"clone-budget": True, "no-unsafe": True, "uses-for": True}
    results = {c["id"]: c["passed"] for c in run_static_checks(bundle, {"src/lib.rs": code + " fn g(a: String){ a.clone(); unsafe {} }"})}
    assert results == {"clone-budget": False, "no-unsafe": False, "uses-for": True}


def test_sanitize_submission_accepts_only_editable_and_pins_readonly():
    bundle = ExerciseBundle(id="X", language="java", mode="unit_test", limits=Limits(), editable=["A.java"],
                            readonly_files={"Given.java": "class Given {}"})
    clean = sanitize_submission(bundle, {"A.java": "class A {}", "Given.java": "class Given { int hacked; }", "../evil": "x"})
    assert clean == {"A.java": "class A {}", "Given.java": "class Given {}"}
    with pytest.raises(SubmissionError):
        sanitize_submission(bundle, {})
    with pytest.raises(SubmissionError):
        sanitize_submission(bundle, {"A.java": "x" * (grading.MAX_FILE_BYTES + 1)})
    with pytest.raises(SubmissionError):
        sanitize_submission(bundle, {"A.java": 123})


@pytest.mark.parametrize("bad", ["../x", "/etc/passwd", "a/../../b", "C:/x", "", "."])
def test_safe_rel_rejects_paths_outside_workdir(bad):
    with pytest.raises(SandboxError):
        _safe_rel(bad)


def test_safe_rel_normalizes():
    assert _safe_rel("src\\lib.rs") == "src/lib.rs"
    assert _safe_rel("./a//b.txt") == "a/b.txt"


def test_grade_question_types():
    single = {"id": "Q1", "type": "single", "answer": ["B"], "explanation": "x"}
    assert grade_question(single, "B") and grade_question(single, ["B"])
    assert not grade_question(single, "A") and not grade_question(single, None)
    multi = {"id": "Q2", "type": "multi", "answer": ["A", "C"], "explanation": "x"}
    assert grade_question(multi, ["C", "A"])
    assert not grade_question(multi, ["A"]) and not grade_question(multi, ["A", "B", "C"]) and not grade_question(multi, "A")
    text = {"id": "Q3", "type": "text", "answer": ["1 2\n3"], "explanation": "x"}
    assert grade_question(text, " 1   2 \r\n3\n\n")
    assert not grade_question(text, "1 2 3")
    relaxed = {"id": "Q4", "type": "text", "answer": ["True"], "normalize": ["case_insensitive"], "explanation": "x"}
    assert grade_question(relaxed, "true")


def test_grade_quiz_scores_and_reports_per_question():
    quiz = load_yaml(FIXTURES / "exercises" / "quiz" / "quiz.yaml")["questions"]
    result = grade_quiz(quiz, {"Q1": "A", "Q2": ["A", "C"], "Q3": "34"})
    assert (result["passed"], result["total"], result["score"], result["status"]) == (2, 3, 66, "failed")
    assert [q["correct"] for q in result["questions"]] == [True, True, False]
    assert grade_quiz(quiz, {"Q1": "A", "Q2": ["C", "A"], "Q3": "33"})["status"] == "passed"
    assert grade_quiz(quiz, {"Q1": "A", "Q2": ["A", "C"], "Q3": "34"}, pass_score=60)["status"] == "passed"


def test_parse_junit_xml_maps_statuses():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="JUnit Jupiter" tests="4">
<testcase name="ok()" classname="CalcPublicTest" time="0.012"><system-out><![CDATA[
unique-id: [engine:junit-jupiter]/[class:CalcPublicTest]/[method:ok()]
display-name: 두 수를 더한다
]]></system-out></testcase>
<testcase name="bad()" classname="CalcPublicTest" time="0.004"><failure message="expected: &lt;4&gt; but was: &lt;3&gt;" type="org.opentest4j.AssertionFailedError">trace</failure>
<system-out><![CDATA[
display-name: 실패하는 테스트
]]></system-out></testcase>
<testcase name="boom()" classname="CalcHiddenTest$Inner" time="0.001"><error message="Index 2 out of bounds for length 1" type="java.lang.ArrayIndexOutOfBoundsException">java.lang.ArrayIndexOutOfBoundsException: Index 2
	at Calc.boom(Calc.java:5)
	at org.junit.Something.run(X.java:1)</error></testcase>
<testcase name="slow()" classname="CalcHiddenTest" time="2.0"><error message="slow() timed out after 2 seconds" type="java.util.concurrent.TimeoutException">t</error></testcase>
</testsuite>"""
    out = {o.name: o for o in toolchains.parse_junit_xml(xml)}
    assert out["ok"].status == "passed" and out["ok"].display_name == "두 수를 더한다" and out["ok"].duration_ms == 12
    assert out["bad"].status == "failed" and "expected: <4>" in out["bad"].message
    assert out["boom"].status == "error" and out["boom"].class_name == "CalcHiddenTest"
    assert "ArrayIndexOutOfBoundsException" in out["boom"].message and "Calc.java:5" in out["boom"].message
    assert "org.junit" not in out["boom"].message
    assert out["slow"].status == "timeout"


def test_rust_test_docs_extracts_korean_descriptions():
    src = "use exercise::f;\n\n/// 빈 입력을 처리한다\n#[test]\nfn handles_empty() {}\n\n#[test]\nfn no_doc() {}\n\n/// 여러 줄\n/// 설명\n#[test]\n#[should_panic]\nfn panics() {}\n"
    docs = toolchains.rust_test_docs(src)
    assert docs["handles_empty"] == "빈 입력을 처리한다"
    assert docs["panics"] == "여러 줄 설명"
    assert "no_doc" not in docs


def test_limits_overrides_are_bounded_to_known_keys():
    limits = Limits.for_language("rust", {"run_timeout_s": 3, "memory_mb": 256, "cpus": 64})
    assert (limits.run_timeout_s, limits.memory_mb, limits.cpus) == (3, 256, 2.0)
    assert Limits.for_language("java").compile_timeout_s == 60


# ───────────── 고정 데이터 실제 채점 ─────────────

@pytest.mark.parametrize("name", EXERCISES)
def test_fixture_exercise_verifies(name):
    report = verify_exercise(load_exercise(name), mode=MODE)
    failed = [c for c in report["checks"] if not c["ok"]]
    assert report["ok"], failed


@pytest.mark.parametrize("name", EXAMPLES)
def test_fixture_example_verifies(name):
    d = FIXTURES / "examples" / name
    meta = load_yaml(d / "example.yaml")
    report = verify_example(Example(id=meta["id"], meta=meta, dir=d), mode=MODE)
    assert report["ok"], report


def test_public_scope_runs_only_public_tests():
    ex = load_exercise("java-unit")
    result = grade(ex.bundle(), ex.solution_files(), scope="public", mode=MODE)
    assert result["status"] == "passed" and result["scope"] == "public"
    assert {t["group"] for t in result["tests"]} == {"public"} and result["total"] == 2
    assert result["static_checks"] == []


def test_compile_error_in_submission_is_reported_at_source_stage():
    ex = load_exercise("java-unit")
    result = grade(ex.bundle(), {"Calc.java": "public class Calc { int broken( }"}, mode=MODE)
    assert result["status"] == "compile_error" and result["compile"]["stage"] == "source"
    assert "error" in result["compile"]["output"] and result["tests"] == []


def test_signature_mismatch_is_reported_at_tests_stage():
    ex = load_exercise("rust-unit")
    result = grade(ex.bundle(), {"src/lib.rs": "pub fn shout(s: String, extra: i32) -> String { format!(\"{s}{extra}\") }"}, mode=MODE)
    assert result["status"] == "compile_error" and result["compile"]["stage"] == "tests"
    assert "E0061" in result["compile"]["output"]


def test_static_check_failure_blocks_pass_even_when_tests_pass():
    ex = load_exercise("rust-unit")
    code = "pub fn shout(s: String) -> String {\n    let moved = s.clone();\n    let n = s.len();\n    format!(\"{}{}\", moved.to_uppercase(), n)\n}\n"
    result = grade(ex.bundle(), {"src/lib.rs": code}, mode=MODE)
    assert result["passed"] == result["total"] == 3
    assert result["status"] == "failed" and not result["static_checks"][0]["passed"]


def test_stdio_reports_expected_and_actual_for_wrong_answer():
    ex = load_exercise("java-stdio")
    wrong = ex.mutants()[0]["files"]
    result = grade(ex.bundle(), wrong, mode=MODE)
    assert result["status"] == "failed"
    first = next(t for t in result["tests"] if t["id"] == "public/01-basic")
    assert first["status"] == "failed" and first["expected"].strip() == "합계: 6" and first["actual"].strip() == "합계: 3"


def test_libtest_result_lines_include_should_panic_and_ignored_with_reason():
    out = ("running 4 tests\n"
           "test adds ... ok\n"
           "test rejects_zero - should panic ... ok\n"
           "test wrong_panic - should panic ... FAILED\n"
           "test slow_case ... ignored, takes too long\n")
    found = dict(toolchains._TEST_LINE.findall(out))
    assert found == {"adds": "ok", "rejects_zero": "ok", "wrong_panic": "FAILED", "slow_case": "ignored"}


PKG_MAIN = ('package app;\n\nimport util.Greeter;\n\npublic class Main {\n    public static void main(String[] args) {\n'
            '        System.out.println(Greeter.greet("Java"));\n    }\n}\n')
PKG_GREETER = ('package util;\n\npublic class Greeter {\n    public static String greet(String name) {\n'
               '        return "Hello, " + name;\n    }\n}\n')


def test_java_main_class_is_derived_from_entry_file_path():
    assert grading.java_main_class({"Main.java": "", "util/Greeter.java": ""}) == "Main"
    assert grading.java_main_class({"app/Main.java": "", "util/Greeter.java": ""}) == "app.Main"
    assert grading.java_main_class({"com/example/app/Main.java": "", "app/Main.java": ""}) == "app.Main"
    assert grading.java_main_class({"Hello.java": "class Hello { public static void main(String[] a) {} }"}) == "Hello"
    assert grading.java_main_class({"A.java": "class A {}"}) == "Main"


def test_java_program_with_packaged_main_runs_by_qualified_name():
    out = grading.run_program("java", {"app/Main.java": PKG_MAIN, "util/Greeter.java": PKG_GREETER}, mode=MODE)
    assert out["status"] == "ok" and out["stdout"].strip() == "Hello, Java"


def test_java_package_declaration_not_matching_directory_fails_to_launch():
    """패키지 선언이 디렉터리와 다르면 컴파일은 되지만 정규화된 이름으로 클래스를 찾지 못한다."""
    wrong = PKG_MAIN.replace("package app;", "package application;")
    out = grading.run_program("java", {"app/Main.java": wrong, "util/Greeter.java": PKG_GREETER}, mode=MODE)
    assert out["compile"]["ok"] and out["status"] == "runtime_error"
    assert "app.Main" in out["stderr"]


def test_test_quality_rejects_tests_that_fail_on_reference():
    ex = load_exercise("java-tq")
    bad = ex.solution_files()["MaxFinderTest.java"].replace("assertEquals(3, MaxFinder.max(new int[] {1, 3, 2}))",
                                                             "assertEquals(99, MaxFinder.max(new int[] {1, 3, 2}))")
    result = grade(ex.bundle(), {"MaxFinderTest.java": bad}, mode=MODE)
    assert result["status"] == "failed" and result["mutants"] == []
    assert "올바른 구현에서 실패" in result["message"]


def test_grade_rejects_non_code_modes():
    ex = load_exercise("quiz")
    with pytest.raises(ValueError):
        grade(ex.bundle(), {})
