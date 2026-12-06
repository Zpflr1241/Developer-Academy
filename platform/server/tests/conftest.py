"""API·저장소 테스트 공통 준비.

임시 콘텐츠 트리
    tests/fixtures/exercises/*를 units/java/J99/exercises/, units/rust/R99/exercises/로 복사하고
    교육과정 계획(J99, J98[계획만], R99), 단원 매니페스트, 강의(예제 포함), 단원 평가, 진단 평가(DIAG-JAVA)를 만든다.
    실제 content/ 디렉터리에는 의존하지 않는다. 모범 답안·평가 테스트·변이·기준 구현·해설 사본에는 SECRET_ 표지를
    주석으로 덧붙여 응답에 새어 나가는지 검사할 수 있게 한다.

실행 방식
    DEVACADEMY_RUNNER가 있으면 그대로, 없으면 Docker를 쓸 수 있을 때 docker, 아니면 local-unsafe.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pytest
import yaml

SERVER_DIR = Path(__file__).resolve().parents[1]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REPO_ROOT = SERVER_DIR.parents[1]
SCHEMAS = REPO_ROOT / "content" / "schemas"

SECRET_MARKERS = ["SECRET_SOLUTION", "SECRET_HIDDEN", "SECRET_MUTANT", "SECRET_REFERENCE", "SECRET_EXPLANATION",
                  "SECRET_WRONG"]

EXERCISE_DIRS = {
    "java-unit": ("java", "J99", "J99-E01"),
    "java-stdio": ("java", "J99", "J99-E02"),
    "java-tq": ("java", "J99", "J99-E03"),
    "quiz": ("java", "J99", "J99-E04"),
    "rust-unit": ("rust", "R99", "R99-E01"),
    "rust-stdio": ("rust", "R99", "R99-E02"),
    "rust-tq": ("rust", "R99", "R99-E03"),
}
EXAMPLE_DIRS = {
    "java-run": "J99-L01-X01", "java-cerr": "J99-L01-X02", "java-rerr": "J99-L01-X03",
    "rust-run": "R99-L01-X01", "rust-cerr": "R99-L01-X02", "rust-rerr": "R99-L01-X03",
}

# 검색 테스트용 고유 낱말
LESSON_WORD = "별칭추적연습"
EXPLANATION_WORD = "해설전용어휘"


def _dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _append_marker(directory: Path, marker: str) -> None:
    if not directory.is_dir():
        return
    for p in directory.rglob("*"):
        if p.is_file() and p.suffix in (".java", ".rs"):
            p.write_text(p.read_text(encoding="utf-8") + f"\n// {marker}\n", encoding="utf-8", newline="\n")


def _alloc(n: int) -> dict:
    return {"types": {"implementation": n, "concept": 0, "debugging": 0, "algorithm": 0, "review": 0, "testing": 0},
            "levels": [n, 0, 0, 0, 0]}


def _question(qid: str, unit: str, prompt: str, answer: str = "A") -> dict:
    return {"id": qid, "unit": unit, "type": "single", "prompt": prompt,
            "options": [{"id": "A", "text": "첫째 선택지"}, {"id": "B", "text": "둘째 선택지"}],
            "answer": [answer], "explanation": f"{qid}의 정답은 {answer}이다. 근거를 설명하는 해설 문장이다."}


def lesson_md(front: dict, body: str) -> str:
    return "---\n" + yaml.safe_dump(front, allow_unicode=True, sort_keys=False) + "---\n" + body


def build_content(root: Path) -> Path:
    """임시 콘텐츠 트리를 만든다. 반환: 콘텐츠 루트."""
    curr = root / "curriculum"
    schedule = [{"week": w, "focus": f"{w}주차 학습 계획", "items": []} for w in range(1, 27)]
    schedule[0]["items"] = ["DIAG-JAVA", "J99"]
    _dump(curr / "program.yaml", {
        "title": "테스트 교육과정",
        "weeks": 26,
        "targets": {"exercises": {"java": 150, "rust": 150},
                    "types": {"implementation": 120, "concept": 48, "debugging": 45, "algorithm": 36, "review": 27, "testing": 24},
                    "levels": [60, 90, 90, 45, 15], "units": {"java": 24, "rust": 20},
                    "lessons": {"java": [90, 120], "rust": [80, 100]},
                    "examples": {"java": [150, 200], "rust": [120, 180]}, "projects": {"java": 6, "rust": 6}},
        "schedule": schedule,
        "projects": [{"id": "J-P01", "track": "java", "title": "테스트 프로젝트", "summary": "테스트용 프로젝트 계획이다. 실제 콘텐츠가 아니다.",
                      "prerequisites": ["J99"], "level": 2, "design_first": False}],
        "assessments": [
            {"id": "DIAG-JAVA", "kind": "diagnostic", "track": "java", "title": "Java 진단", "covers": ["J99"]},
            {"id": "J-MID1", "kind": "midterm", "track": "java", "title": "Java 중간 평가", "covers": ["J99", "J98"]},
        ],
        "supplements": [{"id": "S-MATH01", "title": "집합과 논리", "summary": "테스트용 보충 교재 계획", "category": "math"}],
    })
    _dump(curr / "java" / "units.yaml", {
        "track": "java", "title": "Java 테스트 트랙", "description": "채점기와 API를 검증하기 위한 테스트용 Java 트랙이다.",
        "units": [
            {"id": "J99", "order": 1, "title": "검증용 배열 단원",
             "summary": "채점기와 API 동작을 검증하기 위한 테스트 단원이다. 배열 참조와 별칭을 다룬다.",
             "objectives": ["배열 참조를 설명한다", "별칭을 추적한다", "채점 결과를 해석한다"],
             "prerequisites": [], "weeks": [1], "exercise_count": 6, "allocation": _alloc(6),
             "lessons": [{"id": "J99-L01", "title": "배열과 별칭", "summary": "배열 참조와 별칭을 다루는 강의 계획"},
                         {"id": "J99-L02", "title": "표준 입출력", "summary": "표준 입출력과 테스트를 다루는 강의 계획"},
                         {"id": "J99-L03", "title": "아직 없는 강의", "summary": "계획만 있고 제작되지 않은 강의"}],
             "planned_examples": 3},
            {"id": "J98", "order": 2, "title": "계획만 있는 단원",
             "summary": "아직 콘텐츠가 제작되지 않은 단원이다. 계획 정보만 응답해야 한다.",
             "objectives": ["계획 단원 목표 하나", "계획 단원 목표 둘", "계획 단원 목표 셋"],
             "prerequisites": ["J99"], "weeks": [2], "exercise_count": 1, "allocation": _alloc(1),
             "lessons": [{"id": "J98-L01", "title": "계획 강의 하나", "summary": "계획만 있는 강의 하나"},
                         {"id": "J98-L02", "title": "계획 강의 둘", "summary": "계획만 있는 강의 둘"}],
             "planned_examples": 1},
        ]})
    _dump(curr / "rust" / "units.yaml", {
        "track": "rust", "title": "Rust 테스트 트랙", "description": "채점기와 API를 검증하기 위한 테스트용 Rust 트랙이다.",
        "units": [
            {"id": "R99", "order": 1, "title": "검증용 소유권 단원",
             "summary": "Rust 채점 경로를 검증하기 위한 테스트 단원이다. 소유권 이동을 다룬다.",
             "objectives": ["소유권 이동을 설명한다", "이동 오류를 고친다", "테스트를 작성한다"],
             "prerequisites": [], "weeks": [3], "exercise_count": 3, "allocation": _alloc(3),
             "lessons": [{"id": "R99-L01", "title": "소유권 이동", "summary": "소유권 이동을 다루는 강의 계획"},
                         {"id": "R99-L02", "title": "계획 강의", "summary": "계획만 있는 Rust 강의"}],
             "planned_examples": 3},
        ]})

    def plan(eid, unit, title, etype, mode, starter, lesson):
        return {"id": eid, "unit": unit, "title": title, "type": etype, "level": 1, "grading_mode": mode, "starter": starter,
                "estimated_minutes": 5, "objective": "테스트용 문제 계획의 목표 문장이다", "concepts": ["테스트"], "lesson": lesson}

    _dump(curr / "java" / "exercise-plan.yaml", {"track": "java", "exercises": [
        plan("J99-E01", "J99", "Java 단위 테스트", "implementation", "unit_test", "skeleton", "J99-L01"),
        plan("J99-E02", "J99", "Java 표준 입출력", "implementation", "stdio", "none", "J99-L02"),
        plan("J99-E03", "J99", "Java 테스트 작성", "testing", "test_quality", "partial", "J99-L02"),
        plan("J99-E04", "J99", "Java 퀴즈", "concept", "quiz", "n/a", "J99-L01"),
        plan("J99-E05", "J99", "설계 자가 점검", "review", "rubric", "none", "J99-L02"),
        plan("J99-E06", "J99", "아직 없는 문제", "implementation", "unit_test", "skeleton", "J99-L02"),
        plan("J98-E01", "J98", "계획 단원 문제", "implementation", "unit_test", "skeleton", "J98-L01"),
    ]})
    _dump(curr / "rust" / "exercise-plan.yaml", {"track": "rust", "exercises": [
        plan("R99-E01", "R99", "Rust 단위 테스트", "debugging", "unit_test", "compile_error", "R99-L01"),
        plan("R99-E02", "R99", "Rust 표준 입출력", "implementation", "stdio", "skeleton", "R99-L01"),
        plan("R99-E03", "R99", "Rust 테스트 작성", "testing", "test_quality", "partial", "R99-L01"),
    ]})

    # 단원 매니페스트
    j99 = root / "units" / "java" / "J99"
    r99 = root / "units" / "rust" / "R99"
    _dump(j99 / "unit.yaml", {
        "id": "J99", "track": "java", "title": "검증용 배열 단원",
        "summary": "채점기와 API 동작을 검증하기 위한 테스트 단원이다. 배열 참조와 별칭을 다룬다.",
        "objectives": ["배열 참조를 설명한다", "별칭을 추적한다", "채점 결과를 해석한다"],
        "lessons": ["J99-L01", "J99-L02"], "exercises": ["J99-E01", "J99-E02", "J99-E03", "J99-E04", "J99-E05"],
        "assessments": {"pre": "J99-PRE", "post": "J99-POST"}, "version": "1.0.0", "status": "published"})
    _dump(r99 / "unit.yaml", {
        "id": "R99", "track": "rust", "title": "검증용 소유권 단원",
        "summary": "Rust 채점 경로를 검증하기 위한 테스트 단원이다. 소유권 이동을 다룬다.",
        "objectives": ["소유권 이동을 설명한다", "이동 오류를 고친다", "테스트를 작성한다"],
        "lessons": ["R99-L01"], "exercises": ["R99-E01", "R99-E02", "R99-E03"],
        "assessments": {"pre": "R99-PRE", "post": "R99-POST"}, "version": "1.0.0", "status": "published"})

    # 문제 (고정 데이터 사본 + 비밀 표지)
    for name, (track, unit, eid) in EXERCISE_DIRS.items():
        dest = root / "units" / track / unit / "exercises" / eid
        shutil.copytree(FIXTURES / "exercises" / name, dest)
        _append_marker(dest / "solution", "SECRET_SOLUTION")
        _append_marker(dest / "tests" / "hidden", "SECRET_HIDDEN")
        _append_marker(dest / "mutants", "SECRET_MUTANT")
        _append_marker(dest / "reference", "SECRET_REFERENCE")
        _write(dest / "explanation.md", f"## 접근\n\nSECRET_EXPLANATION {EXPLANATION_WORD} 배열 별칭 해설이다.\n")
        _write(dest / "wrong-answers.md", "SECRET_WRONG 흔한 오답 정리\n")
    # rubric 방식 문제 (고정 데이터에 없으므로 여기서 만든다)
    rub = j99 / "exercises" / "J99-E05"
    _dump(rub / "exercise.yaml", {
        "id": "J99-E05", "title": "설계 자가 점검", "language": "java", "unit": "J99", "type": "review", "level": 1,
        "estimated_minutes": 5, "objectives": ["설계를 스스로 점검한다"], "prerequisites": [], "related_lessons": ["J99-L02"],
        "grading": {"mode": "rubric", "rubric": [{"id": "naming", "description": "이름이 역할을 드러낸다"},
                                                 {"id": "no-duplication", "description": "중복 코드가 없다"},
                                                 {"id": "small-methods", "description": "메서드가 한 가지 일만 한다"}]},
        "environment": {"runtime": "none"}, "files": {"editable": ["DESIGN.md"]}, "starter": {"state": "none"},
        "tests": {}, "version": "1.0.0", "status": "published"})
    _write(rub / "statement.md", "## 문제\n\n설계 문서를 작성하고 스스로 점검한다.\n")
    for i in (1, 2, 3):
        _write(rub / "hints" / f"{i}.md", f"자가 점검 힌트 {i}\n")
    _write(rub / "solution" / "DESIGN.md", "SECRET_SOLUTION 모범 설계 문서\n")
    _write(rub / "explanation.md", "SECRET_EXPLANATION 설계 해설\n")
    _write(rub / "wrong-answers.md", "SECRET_WRONG 설계 오답\n")

    # 강의와 예제
    def lesson(unit_dir: Path, front: dict, body: str, examples: list[tuple[str, str]]):
        ldir = unit_dir / "lessons" / front["id"]
        _write(ldir / "lesson.md", lesson_md(front, body))
        for src, xid in examples:
            shutil.copytree(FIXTURES / "examples" / src, ldir / "examples" / xid)
            meta = yaml.safe_load((ldir / "examples" / xid / "example.yaml").read_text(encoding="utf-8"))
            assert meta["id"] == xid

    common = {"estimated_minutes": 30, "references": [{"title": "공식 문서", "url": "https://docs.oracle.com/javase/specs/"}],
              "version": "1.0.0", "status": "published"}
    lesson(j99, {"id": "J99-L01", "unit": "J99", "title": "배열과 별칭", "order": 1,
                 "summary": "배열 변수는 참조를 담으며 대입하면 별칭이 생긴다는 사실을 확인한다.",
                 "objectives": ["배열 대입이 참조 복사임을 설명한다", "별칭이 생기는 과정을 예측한다"],
                 "prerequisites": [], "related_exercises": ["J99-E04", "J99-E01"],
                 "examples": ["J99-L01-X01", "J99-L01-X02", "J99-L01-X03"], **common},
           f"## 학습 목표\n\n배열 대입이 참조 복사임을 설명한다. {LESSON_WORD}을 한다.\n\n"
           "## 실행 예제\n\n{{example:J99-L01-X01}}\n\n두 변수는 같은 배열을 가리킨다.\n\n"
           "## 오류 예제\n\n{{example:J99-L01-X02}}\n\n{{example:J99-L01-X03}}\n\n"
           "## 자기 설명 확인 문제\n\n<details><summary>모범 설명 보기</summary>\n\n참조가 복사된다.\n\n</details>\n",
           [("java-run", "J99-L01-X01"), ("java-cerr", "J99-L01-X02"), ("java-rerr", "J99-L01-X03")])
    lesson(j99, {"id": "J99-L02", "unit": "J99", "title": "표준 입출력과 테스트", "order": 2,
                 "summary": "Scanner로 입력을 읽고 공개 테스트 결과를 해석하는 방법을 익힌다.",
                 "objectives": ["표준 입력을 읽는다", "테스트 결과를 해석한다"],
                 "prerequisites": ["J99-L01"], "related_exercises": ["J99-E02", "J99-E03", "J99-E05"],
                 "examples": [], **common},
           "## 학습 목표\n\n표준 입력을 읽는다. [앞 강의](lesson:J99-L01)를 참고한다.\n", [])
    lesson(r99, {"id": "R99-L01", "unit": "R99", "title": "소유권 이동", "order": 1,
                 "summary": "값을 다른 변수에 대입하면 소유권이 이동한다는 규칙을 확인한다.",
                 "objectives": ["소유권 이동을 설명한다", "이동 오류 메시지를 읽는다"],
                 "prerequisites": [], "related_exercises": ["R99-E01", "R99-E02", "R99-E03"],
                 "examples": ["R99-L01-X01", "R99-L01-X02", "R99-L01-X03"], **common},
           "## 학습 목표\n\n소유권 이동을 설명한다.\n\n{{example:R99-L01-X01}}\n\n{{example:R99-L01-X02}}\n\n"
           "{{example:R99-L01-X03}}\n",
           [("rust-run", "R99-L01-X01"), ("rust-cerr", "R99-L01-X02"), ("rust-rerr", "R99-L01-X03")])

    # 평가
    _dump(j99 / "assessments" / "J99-POST.yaml", {
        "id": "J99-POST", "kind": "unit_post", "title": "J99 학습 후 평가", "description": "J99 단원 학습 후 평가 문항이다.",
        "unit": "J99", "questions": [_question(f"J99-POST-Q0{i}", "J99", f"J99 학습 후 평가 문항 {i}번 질문이다.") for i in (1, 2, 3, 4)],
        "version": "1.0.0", "status": "published"})
    _dump(root / "assessments" / "DIAG-JAVA.yaml", {
        "id": "DIAG-JAVA", "kind": "diagnostic", "title": "Java 진단 평가", "description": "Java 시작 단원을 정하는 진단 평가다.",
        "track": "java", "covers": ["J99"], "thresholds": {"mastered": 0.8, "review": 0.5},
        "questions": [_question(f"DIAG-JAVA-Q0{i}", "J99", f"진단 평가 문항 {i}번 질문이다.") for i in range(1, 6)],
        "version": "1.0.0", "status": "published"})
    return root


@pytest.fixture(scope="session")
def content_dir(tmp_path_factory) -> Path:
    return build_content(tmp_path_factory.mktemp("content"))


@pytest.fixture(scope="session")
def runner_mode() -> str:
    """채점 테스트가 쓸 실행 방식. 결정한 값을 DEVACADEMY_RUNNER에 넣어 서버 코드도 같은 방식을 쓰게 한다."""
    from devacademy.runner.sandbox import runner_health

    mode = os.environ.get("DEVACADEMY_RUNNER")
    if not mode:
        mode = "docker" if runner_health("docker")["available"] else "local-unsafe"
        os.environ["DEVACADEMY_RUNNER"] = mode
    return mode


@pytest.fixture
def sandbox(runner_mode):
    """실제 코드 실행이 필요한 테스트. 실행 환경이 없으면 건너뛴다."""
    from devacademy.runner.sandbox import runner_health

    health = runner_health(runner_mode)
    if not health["available"]:
        pytest.skip(f"실행 환경({runner_mode})을 사용할 수 없다")
    return runner_mode


@pytest.fixture
def app(content_dir, tmp_path):
    from devacademy.api import create_app

    return create_app(content_dir=content_dir, data_dir=tmp_path / "data")


@pytest.fixture
def client(app):
    from fastapi.testclient import TestClient

    with TestClient(app) as c:
        yield c


@pytest.fixture
def state(app):
    return app.state.devacademy


def read_fixture(*parts: str) -> str:
    return (FIXTURES.joinpath(*parts)).read_text(encoding="utf-8")


def files_of(directory: Path) -> list[dict]:
    return [{"path": p.relative_to(directory).as_posix(), "content": p.read_text(encoding="utf-8")}
            for p in sorted(directory.rglob("*")) if p.is_file()]


def assert_no_secrets(payload, *extra: str) -> None:
    import json

    text = json.dumps(payload, ensure_ascii=False)
    for marker in SECRET_MARKERS + list(extra):
        assert marker not in text, f"응답에 비공개 내용이 새어 나갔다: {marker}"
