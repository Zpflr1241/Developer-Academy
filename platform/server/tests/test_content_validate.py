"""검증기의 검증.

콘텐츠 정적 검증기(devacademy.content.validate)와 교육과정 계획 검증기(scripts/check_curriculum_plan.py)가
결함을 실제로 잡아내는지 확인한다. 실제 콘텐츠(계획 전체 + 대표 단원 J04)의 사본에 결함을 하나씩 심고
검증기가 그 결함을 오류로 보고하는지 본다. 아무것도 잡지 못하는 검증기는 통과 판정의 근거가 될 수 없다.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from devacademy.content.validate import validate

REPO = Path(__file__).resolve().parents[3]
CONTENT = REPO / "content"
UNIT = "J04"
UDIR = Path("units") / "java" / UNIT


def _ignore_large(directory: str, names: list[str]) -> list[str]:
    # 대규모 테스트 데이터는 구조 검증과 무관하므로 복사하지 않는다 (짝을 이루는 .in/.out을 함께 제외)
    skip = []
    for n in names:
        p = Path(directory) / n
        if p.is_file() and p.suffix in (".in", ".out"):
            if max((p.with_suffix(s).stat().st_size if p.with_suffix(s).is_file() else 0) for s in (".in", ".out")) > 256 * 1024:
                skip.append(n)
    return skip


@pytest.fixture(scope="module")
def base(tmp_path_factory) -> Path:
    root = tmp_path_factory.mktemp("content-base")
    shutil.copytree(CONTENT / "schemas", root / "schemas")
    shutil.copytree(CONTENT / "curriculum", root / "curriculum")
    shutil.copytree(CONTENT / UDIR, root / UDIR, ignore=_ignore_large)
    return root


@pytest.fixture
def tree(base: Path, tmp_path: Path) -> Path:
    root = tmp_path / "content"
    shutil.copytree(base, root)
    return root


def errors_for(root: Path) -> list[str]:
    result = validate(root, UNIT)
    return [f"{e['path']}: {e['message']}" for e in result["errors"]]


def assert_caught(root: Path, pattern: str) -> None:
    errs = errors_for(root)
    assert any(re.search(pattern, e) for e in errs), f"검증기가 결함을 잡지 못했다 (기대 패턴: {pattern})\n" + "\n".join(errs[:10])


def edit(path: Path, fn) -> None:
    path.write_text(fn(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")


def edit_yaml(path: Path, fn) -> None:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    fn(doc)
    path.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), encoding="utf-8", newline="\n")


def edit_front_matter(path: Path, fn) -> None:
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---\n", 2)
    doc = yaml.safe_load(fm)
    fn(doc)
    path.write_text("---\n" + yaml.safe_dump(doc, allow_unicode=True, sort_keys=False) + "---\n" + body, encoding="utf-8", newline="\n")


def test_real_unit_copy_is_valid(tree: Path):
    """결함을 심지 않은 사본은 오류가 없어야 한다 (이후 테스트의 기준선)."""
    assert errors_for(tree) == []


def test_missing_hint_is_caught(tree: Path):
    (tree / UDIR / "exercises" / "J04-E02" / "hints" / "2.md").unlink()
    assert_caught(tree, r"J04-E02/hints.*힌트 3개")


def test_metadata_deviating_from_plan_is_caught(tree: Path):
    edit_yaml(tree / UDIR / "exercises" / "J04-E02" / "exercise.yaml", lambda d: d.update(level=4))
    assert_caught(tree, r"J04-E02/exercise\.yaml.*level가 계획과 다르다")


def test_schema_violation_is_caught(tree: Path):
    edit_yaml(tree / UDIR / "exercises" / "J04-E03" / "exercise.yaml", lambda d: d.update(type="homework"))
    assert_caught(tree, r"J04-E03/exercise\.yaml.*스키마 위반")


def test_missing_required_metadata_is_caught(tree: Path):
    edit_yaml(tree / UDIR / "exercises" / "J04-E03" / "exercise.yaml", lambda d: d.pop("estimated_minutes"))
    assert_caught(tree, r"J04-E03/exercise\.yaml.*스키마 위반.*estimated_minutes")


def test_missing_lesson_section_is_caught(tree: Path):
    edit(tree / UDIR / "lessons" / "J04-L01" / "lesson.md", lambda t: t.replace("\n## 동작 원리\n", "\n### 동작 원리\n"))
    assert_caught(tree, r"J04-L01/lesson\.md.*필수 H2 제목 누락.*동작 원리")


def test_broken_internal_link_is_caught(tree: Path):
    edit(tree / UDIR / "lessons" / "J04-L01" / "lesson.md", lambda t: t + "\n[없는 강의](lesson:J04-L99)\n")
    assert_caught(tree, r"내부 링크가 존재하지 않는 ID.*J04-L99")


def test_link_kind_mismatch_and_raw_path_link_are_caught(tree: Path):
    edit(tree / UDIR / "exercises" / "J04-E02" / "statement.md",
         lambda t: t + "\n[강의](exercise:J04-L01) [파일](../J04-E03/statement.md)\n")
    assert_caught(tree, r"내부 링크의 종류가 ID와 맞지 않는다")
    assert_caught(tree, r"허용되지 않는 링크 형식")


def test_example_directive_without_example_is_caught(tree: Path):
    edit(tree / UDIR / "lessons" / "J04-L02" / "lesson.md", lambda t: t + "\n{{example:J04-L02-X99}}\n")
    assert_caught(tree, r"존재하지 않는 예제를 참조.*J04-L02-X99")


def test_declared_example_not_used_in_body_is_caught(tree: Path):
    edit(tree / UDIR / "lessons" / "J04-L02" / "lesson.md", lambda t: t.replace("{{example:J04-L02-X01}}", "(예제 생략)"))
    assert_caught(tree, r"예제가 본문에서 사용되지 않았다.*J04-L02-X01")


def test_missing_example_source_is_caught(tree: Path):
    (tree / UDIR / "lessons" / "J04-L02" / "examples" / "J04-L02-X01" / "Main.java").unlink()
    assert_caught(tree, r"J04-L02-X01/example\.yaml.*files에 나열된 파일이 없다")


def test_unknown_prerequisite_is_caught(tree: Path):
    edit_yaml(tree / UDIR / "exercises" / "J04-E02" / "exercise.yaml", lambda d: d.update(prerequisites=["J04-L01", "J04-E77"]))
    assert_caught(tree, r"스키마 위반|존재하지 않는 선수 학습 ID.*J04-E77")


def test_prerequisite_outside_ancestor_units_is_caught(tree: Path):
    # J10(컬렉션)은 J04의 선수 단원이 아니다: 배우지 않은 내용을 전제하는 문제
    edit_yaml(tree / UDIR / "exercises" / "J04-E02" / "exercise.yaml", lambda d: d.update(prerequisites=["J10"]))
    assert_caught(tree, r"선수 학습 J10는 이 단원의 선수 단원 범위")


def test_prerequisite_cycle_is_caught(tree: Path):
    edit_front_matter(tree / UDIR / "lessons" / "J04-L01" / "lesson.md", lambda d: d.update(prerequisites=["J04-L02"]))
    result = validate(tree)  # 순환 검사는 전체 검증에서 수행한다
    assert any("순환" in e["message"] for e in result["errors"]), [e["message"] for e in result["errors"]][:8]


def test_placeholder_text_is_caught(tree: Path):
    edit(tree / UDIR / "exercises" / "J04-E02" / "explanation.md", lambda t: t + "\nTODO: 나중에 보강\n")
    assert_caught(tree, r"J04-E02/explanation\.md.*자리 표시자")


def test_starter_todo_macro_is_not_a_placeholder(tree: Path):
    # 시작 코드의 미구현 표시(todo!)는 자리 표시자가 아니다 (거짓 양성 방지)
    p = tree / UDIR / "exercises" / "J04-E02" / "starter" / "Note.rs"
    p.write_text('fn f() { todo!("구현하세요") }\n', encoding="utf-8", newline="\n")
    assert not any("자리 표시자" in e for e in errors_for(tree))


def test_empty_file_is_caught(tree: Path):
    (tree / UDIR / "exercises" / "J04-E02" / "wrong-answers.md").write_text("", encoding="utf-8")
    assert_caught(tree, r"J04-E02/wrong-answers\.md.*빈 파일")


def test_control_character_from_mangled_escape_is_caught(tree: Path):
    """정규식의 단어 경계 표기가 백스페이스 문자로 바뀌어 저장된 경우를 잡는다."""
    target = tree / UDIR / "exercises" / "J04-E02" / "statement.md"
    edit(target, lambda s: s + "\n패턴: " + chr(0x08) + "else" + chr(0x08) + "\n")
    assert_caught(tree, r"J04-E02/statement\.md.*제어 문자 또는 비문자 U\+0008")


def test_noncharacter_from_mangled_unicode_escape_is_caught(tree: Path):
    """유니코드 이스케이프가 실제 문자(U+FFFF)로 바뀌어 저장된 경우를 잡는다."""
    target = next((tree / UDIR / "lessons" / "J04-L04" / "examples").glob("*/Main.java"))
    edit(target, lambda s: s + "\n// char max = '" + chr(0xFFFF) + "';\n")
    assert_caught(tree, r"Main\.java.*제어 문자 또는 비문자 U\+FFFF")


def test_sensitive_data_is_caught(tree: Path):
    # 가짜 연락처는 실행 시점에 조립한다. 저장소에는 연락처처럼 보이는 문자열을 남기지 않는다
    # (저장소 전체의 민감 정보 검사에 예외 목록을 두지 않기 위해서다).
    fake_email = "honggildong" + "@" + "somecompany" + ".co.kr"
    fake_phone = "-".join(["010", "1234", "5678"])
    edit(tree / UDIR / "exercises" / "J04-E02" / "statement.md", lambda t: t + f"\n문의: {fake_email}, {fake_phone}\n")
    assert_caught(tree, r"이메일 주소로 보이는 문자열")
    assert_caught(tree, r"휴대전화 번호로 보이는 문자열")


def test_java_test_without_display_name_is_caught(tree: Path):
    tests = tree / UDIR / "exercises" / "J04-E02" / "tests" / "public"
    target = next(tests.glob("*.java"))
    edit(target, lambda t: re.sub(r"[ \t]*@DisplayName\([^\n]*\)\n", "", t, count=1))
    assert_caught(tree, r"@DisplayName이 필요하다")


def test_missing_hidden_tests_are_caught(tree: Path):
    shutil.rmtree(tree / UDIR / "exercises" / "J04-E02" / "tests" / "hidden")
    assert_caught(tree, r"J04-E02/tests/hidden.*hidden 테스트 디렉터리가 없다")


def test_missing_solution_file_is_caught(tree: Path):
    shutil.rmtree(tree / UDIR / "exercises" / "J04-E02" / "solution")
    assert_caught(tree, r"모범 답안에 편집 대상 파일이 없다")


def test_unpaired_stdio_case_is_caught(tree: Path):
    cases = tree / UDIR / "exercises" / "J04-E05" / "tests" / "public"
    next(cases.glob("*.out")).unlink()
    assert_caught(tree, r"짝이 되는 \.out 파일이 없다")


def _move_stdio_entry(tree: Path, new_rel: str) -> None:
    """J04-E05의 진입점 Main.java를 시작 코드·모범 답안·변이 전부에서 new_rel 경로로 옮긴다."""
    ex = tree / UDIR / "exercises" / "J04-E05"
    meta = yaml.safe_load((ex / "exercise.yaml").read_text(encoding="utf-8"))
    for sub in ["starter", "solution", *[m["path"] for m in meta["mutants"]]]:
        target = ex / sub / new_rel
        target.parent.mkdir(parents=True, exist_ok=True)
        (ex / sub / "Main.java").rename(target)
    edit_yaml(ex / "exercise.yaml", lambda d: d["files"].update(editable=[new_rel]))


def test_stdio_entry_point_in_package_directory_is_accepted(tree: Path):
    _move_stdio_entry(tree, "app/Main.java")
    assert not [e for e in errors_for(tree) if "진입점" in e]


def test_stdio_without_entry_point_is_caught(tree: Path):
    _move_stdio_entry(tree, "app/Runner.java")
    assert_caught(tree, r"J04-E05/exercise\.yaml.*stdio 문제는 진입점 Main\.java가 필요하다")


def test_quiz_answer_not_in_options_is_caught(tree: Path):
    def break_answer(doc):
        q = next(q for q in doc["questions"] if q["type"] == "single")
        q["answer"] = ["H"]
    edit_yaml(tree / UDIR / "exercises" / "J04-E01" / "quiz.yaml", break_answer)
    assert_caught(tree, r"J04-E01/quiz\.yaml.*정답 H가 선택지에 없다")


def test_duplicate_assessment_question_id_is_caught(tree: Path):
    def dup(doc):
        doc["questions"][1]["id"] = doc["questions"][0]["id"]
    edit_yaml(tree / UDIR / "assessments" / "J04-POST.yaml", dup)
    assert_caught(tree, r"J04-POST\.yaml.*문항 ID 중복")


def test_question_reused_between_pre_and_post_is_caught(tree: Path):
    pre = yaml.safe_load((tree / UDIR / "assessments" / "J04-PRE.yaml").read_text(encoding="utf-8"))
    edit_yaml(tree / UDIR / "assessments" / "J04-POST.yaml", lambda d: d["questions"][0].update(prompt=pre["questions"][0]["prompt"]))
    assert_caught(tree, r"사전 진단과 같은 문항을 재사용")


def test_unit_manifest_missing_exercise_is_caught(tree: Path):
    edit_yaml(tree / UDIR / "unit.yaml", lambda d: d["exercises"].pop())
    assert_caught(tree, r"unit\.yaml.*exercises가 계획의 문제 목록과 다르다")


def test_unplanned_exercise_directory_is_caught(tree: Path):
    shutil.copytree(tree / UDIR / "exercises" / "J04-E02", tree / UDIR / "exercises" / "J04-E09")
    assert_caught(tree, r"J04-E09.*계획에 없는 문제")


def test_crlf_line_endings_are_caught(tree: Path):
    p = tree / UDIR / "exercises" / "J04-E02" / "statement.md"
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert_caught(tree, r"J04-E02/statement\.md.*CRLF")


# ───────────── 독립 검증에서 반복된 결함을 잡는 규칙 ─────────────

LESSON = UDIR / "lessons" / "J04-L01" / "lesson.md"
BS = chr(92)


def messages_for(root: Path, level: str = "errors") -> list[str]:
    return [f"{e['path']}: {e['message']}" for e in validate(root, UNIT)[level]]


def test_host_path_trace_in_quoted_output_is_caught(tree: Path):
    quoted = "error: 인용한 출력 --> C:" + BS + "Users" + BS + "someone" + BS + "AppData" + BS + "Local" + BS + "Temp" + BS + "x" + BS + "Main.java:3"
    edit(tree / LESSON, lambda s: s + chr(10) + quoted + chr(10))
    assert_caught(tree, r"J04-L01/lesson[.]md.*제작 환경의 경로 흔적")


def test_agent_temp_directory_trace_is_caught(tree: Path):
    edit(tree / UDIR / "exercises" / "J04-E02" / "explanation.md", lambda s: s + chr(10) + "실행 위치: /tmp/claude/work/Main.java" + chr(10))
    assert_caught(tree, r"J04-E02/explanation[.]md.*제작 환경의 경로 흔적")


def test_panic_quote_without_thread_id_is_caught(tree: Path):
    edit(tree / LESSON, lambda s: s + chr(10) + "thread 'main' panicked at src/main.rs:2:5:" + chr(10))
    assert_caught(tree, r"J04-L01/lesson[.]md.*panic 출력 인용에 스레드 번호가 없다")


def test_panic_quote_with_thread_id_or_schematic_name_is_accepted(tree: Path):
    ok = "thread 'main' (4821) panicked at src/main.rs:2:5:" + chr(10) + "모양은 thread '...' panicked at 파일:줄:열 이다" + chr(10)
    edit(tree / LESSON, lambda s: s + chr(10) + ok)
    assert not [m for m in messages_for(tree) if "panic 출력 인용" in m]


def _single_questions(doc: dict) -> list[dict]:
    return [q for q in doc["questions"] if q["type"] == "single"]


def test_correct_option_always_longest_is_caught(tree: Path):
    def pad_answers(doc):
        for q in _single_questions(doc):
            for o in q["options"]:
                o["text"] = o["text"][:20] if o["id"] not in q["answer"] else o["text"] + " " + "그리고 이 선택지에만 붙은 긴 부연 설명 " * 3
    edit_yaml(tree / UDIR / "assessments" / "J04-PRE.yaml", pad_answers)
    assert_caught(tree, r"J04-PRE[.]yaml.*정답이 가장 긴 선택지인 문항")


def test_correct_option_always_in_same_position_is_caught(tree: Path):
    def answers_first(doc):
        for q in _single_questions(doc):
            q["options"].sort(key=lambda o: o["id"] not in q["answer"])
    edit_yaml(tree / UDIR / "assessments" / "J04-PRE.yaml", answers_first)
    assert_caught(tree, r"J04-PRE[.]yaml.*정답이 1번째 선택지에 몰려 있다")


def test_balanced_choices_raise_no_bias_error(tree: Path):
    assert not [m for m in messages_for(tree) if "선택지에 몰려" in m or "가장 긴 선택지" in m]


def test_quiz_question_reused_in_post_assessment_is_caught(tree: Path):
    quiz = yaml.safe_load((tree / UDIR / "exercises" / "J04-E01" / "quiz.yaml").read_text(encoding="utf-8"))
    src = next(q for q in quiz["questions"] if q["type"] == "single")

    def reuse(doc):
        q = doc["questions"][0]
        q.update(type="single", prompt=src["prompt"], options=src["options"], answer=src["answer"])
    edit_yaml(tree / UDIR / "assessments" / "J04-POST.yaml", reuse)
    assert_caught(tree, r"J04-E01/quiz[.]yaml.*J04-POST[.]yaml의 J04-POST-Q01과 같은 문항이다")


def _append_solution_to_hint(tree: Path, number: int) -> None:
    ex = tree / UDIR / "exercises" / "J04-E02"
    solution = (ex / "solution" / "ScoreStats.java").read_text(encoding="utf-8")
    edit(ex / "hints" / f"{number}.md", lambda s: s + chr(10) + "```java" + chr(10) + solution + "```" + chr(10))


def test_solution_code_in_first_hint_is_caught(tree: Path):
    _append_solution_to_hint(tree, 1)
    assert_caught(tree, r"J04-E02/hints/1[.]md.*1단계 힌트가 모범 답안에만 있는 코드 줄")


def test_complete_solution_in_third_hint_is_caught(tree: Path):
    _append_solution_to_hint(tree, 3)
    assert_caught(tree, r"J04-E02/hints/3[.]md.*3단계 힌트가 모범 답안 고유 코드")


def test_partial_solution_lines_in_third_hint_are_warned_not_failed(tree: Path):
    # 실제 J04-E02의 3단계 힌트는 답안 고유 줄 일부만 담고 있다: 오류가 아니라 경고여야 한다
    assert not [m for m in messages_for(tree) if "J04-E02/hints/3.md" in m]
    assert [m for m in messages_for(tree, "warnings") if "J04-E02/hints/3.md" in m and "3단계 힌트" in m]


# ───────────── 교육과정 계획 검증기 ─────────────

CHECKER = REPO / "scripts" / "check_curriculum_plan.py"


def run_checker(root: Path) -> dict:
    p = subprocess.run([sys.executable, str(CHECKER), "--json", "--content-dir", str(root)], capture_output=True)
    out = p.stdout.decode("utf-8", errors="replace")
    result = json.loads(out[out.index("{"):])
    result["exit"] = p.returncode
    return result


def test_plan_checker_accepts_real_plan(tree: Path):
    result = run_checker(tree)
    assert result["ok"] and result["exit"] == 0, result["errors"][:5]
    assert result["stats"]["total"]["exercises"] == 300


def test_plan_checker_catches_missing_exercise(tree: Path):
    edit_yaml(tree / "curriculum" / "java" / "exercise-plan.yaml", lambda d: d["exercises"].pop())
    result = run_checker(tree)
    assert not result["ok"] and result["exit"] == 1
    assert any("300" in e or "계획된 문제 수" in e for e in result["errors"])


def test_plan_checker_catches_type_distribution_change(tree: Path):
    def flip(doc):
        ex = next(e for e in doc["exercises"] if e["unit"] == "R05" and e["type"] == "implementation")
        ex.update(type="algorithm")
    edit_yaml(tree / "curriculum" / "rust" / "exercise-plan.yaml", flip)
    result = run_checker(tree)
    assert not result["ok"]
    assert any("R05: 유형" in e for e in result["errors"]) and any("전체 유형 분포" in e for e in result["errors"])


def test_plan_checker_catches_level_distribution_change(tree: Path):
    def bump(doc):
        ex = next(e for e in doc["exercises"] if e["unit"] == "J10" and e["level"] == 2)
        ex.update(level=5, estimated_minutes=90)
    edit_yaml(tree / "curriculum" / "java" / "exercise-plan.yaml", bump)
    result = run_checker(tree)
    assert any("J10: 난이도 분포" in e for e in result["errors"]) and any("전체 난이도 분포" in e for e in result["errors"])


def test_plan_checker_catches_duplicate_id_and_title(tree: Path):
    def dup(doc):
        doc["exercises"][1]["id"] = doc["exercises"][0]["id"]
        doc["exercises"][3]["title"] = doc["exercises"][2]["title"]
    edit_yaml(tree / "curriculum" / "java" / "exercise-plan.yaml", dup)
    result = run_checker(tree)
    assert any("문제 ID 중복" in e for e in result["errors"]) and any("문제 제목 중복" in e for e in result["errors"])


def test_plan_checker_catches_unit_prerequisite_cycle(tree: Path):
    def cycle(doc):
        next(u for u in doc["units"] if u["id"] == "J01")["prerequisites"] = ["J05"]
    edit_yaml(tree / "curriculum" / "java" / "units.yaml", cycle)
    result = run_checker(tree)
    assert any("순환" in e for e in result["errors"]), result["errors"][:5]


def test_plan_checker_catches_unknown_prerequisite_unit(tree: Path):
    def bad(doc):
        next(u for u in doc["units"] if u["id"] == "R02")["prerequisites"] = ["R99"]
    edit_yaml(tree / "curriculum" / "rust" / "units.yaml", bad)
    result = run_checker(tree)
    assert any("R99" in e for e in result["errors"])


def test_plan_checker_catches_wrong_unit_exercise_count(tree: Path):
    def bad(doc):
        next(u for u in doc["units"] if u["id"] == "J04")["exercise_count"] = 9
    edit_yaml(tree / "curriculum" / "java" / "units.yaml", bad)
    result = run_checker(tree)
    assert any("J04: exercise_count 9 != 명세 8" in e for e in result["errors"])


def test_plan_checker_catches_exercise_pointing_to_foreign_lesson(tree: Path):
    def bad(doc):
        next(e for e in doc["exercises"] if e["id"] == "J05-E01")["lesson"] = "J04-L01"
    edit_yaml(tree / "curriculum" / "java" / "exercise-plan.yaml", bad)
    result = run_checker(tree)
    assert any("J05-E01: lesson J04-L01" in e for e in result["errors"])
