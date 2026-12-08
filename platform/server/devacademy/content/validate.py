"""교육 콘텐츠 정적 검증기.

실행 없이 확인할 수 있는 것을 모두 검사한다: 스키마, ID 규칙과 유일성, 계획과의 일치, 필수 파일,
강의 본문 구성, 예제 지시문, 내부 링크, 선수 학습 그래프(존재하지 않는 ID, 순환), 자리 표시자, 민감 정보.
컴파일·실행이 필요한 검증(모범 답안, 변이, 예제 출력)은 devacademy.runner.verify가 맡는다.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from .repository import EXAMPLE_DIRECTIVE, INTERNAL_LINK, ContentRepository, Exercise, Lesson

REQUIRED_H2 = [
    "학습 목표", "선수 지식", "개념과 배경", "문법과 사용법", "동작 원리", "실행 예제", "오류 예제",
    "흔한 오해와 실패 원인", "실무 적용과 한계", "자기 설명 확인 문제", "관련 실습", "참고 자료",
]
STATEMENT_H2 = {
    "unit_test": ["문제", "요구사항", "구현할 API", "예시", "제약 조건", "채점 방식"],
    "stdio": ["문제", "요구사항", "입출력 형식", "예시", "제약 조건", "채점 방식"],
    "test_quality": ["문제", "요구사항", "채점 방식"],
    "quiz": ["문제"],
    "rubric": ["문제", "요구사항"],
}
PLAN_STARTER_TO_STATE = {
    "skeleton": {"incomplete"}, "partial": {"incomplete"}, "none": {"none"}, "buggy": {"buggy"},
    "compile_error": {"compile_error"}, "passing": {"passing"}, "n/a": {"none"},
}
PLACEHOLDER = re.compile(r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXXX\b|작성 예정|추후 작성|추후 보완|lorem ipsum", re.IGNORECASE)
# 시작 코드의 미구현 표시(todo!("구현하세요"))는 자리 표시자가 아니다
PLACEHOLDER_OK = re.compile(r"todo!\(")
# 텍스트 콘텐츠에 있어서는 안 되는 문자: 탭·줄바꿈을 뺀 제어 문자, 대체 문자(U+FFFD), 비문자(U+FFFE, U+FFFF).
# 편집 도구가 이스케이프 표기(정규식의 단어 경계, 유니코드 이스케이프 등)를 실제 문자로 바꿔 저장한 흔적을 잡는다.
# 이 정의 자체가 같은 문제를 겪지 않도록 코드 포인트 번호로 조립한다.
STRAY_CHARS = re.compile("[" + "".join(chr(c) for c in (*range(0x00, 0x09), 0x0B, 0x0C, *range(0x0E, 0x20), 0x7F, 0xFFFD, 0xFFFE, 0xFFFF)) + "]")
SENSITIVE = [
    (re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Za-z0-9.-]+\.(?:com|net|org|kr|io)\b"), "이메일 주소로 보이는 문자열"),
    (re.compile(r"\b01[016789]-?\d{3,4}-?\d{4}\b"), "휴대전화 번호로 보이는 문자열"),
    (re.compile(r"\b\d{6}-[1-4]\d{6}\b"), "주민등록번호 형식의 문자열"),
    (re.compile(r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token)\b\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]"), "자격증명으로 보이는 문자열"),
    (re.compile(r"\b(?:sk|pk)-[A-Za-z0-9]{20,}\b|\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{30,}\b"), "API 키 형식의 문자열"),
]
# 제작 환경의 경로 흔적: 에이전트가 저장소 밖 임시 디렉터리에서 얻은 출력을 그대로 인용하면 남는다.
# 경로 구분자 두 가지를 모두 잡되, 이 정의가 편집 도구의 이스케이프 변환을 겪지 않도록 chr(92)로 조립한다.
_SEP = "[/" + chr(92) * 2 + "]"
HOST_PATH_TRACE = re.compile(
    "[A-Za-z]:" + _SEP + "+Users" + _SEP + "|AppData" + _SEP + "|" + _SEP + "Temp" + _SEP + "+claude|/tmp/claude|"
    + _SEP + "[.]claude" + _SEP + "|scratchpad", re.IGNORECASE)
# rustc 1.96의 panic 출력은 thread 'main' (번호) panicked at ... 형태다. 번호 없이 인용한 것은 실제 출력이 아니다.
# 이름 자리에 줄임표를 쓴 도식 표기('...')는 대상이 아니다.
RUST_PANIC_NO_ID = re.compile("thread '[A-Za-z_][A-Za-z0-9_:]*' panicked at")
CODE_SUFFIXES = (".java", ".rs")
NOT_CODE_PREFIXES = ("//", "/*", "*", "import ", "use ", "package ", "#[", "@", "}", "{")
CODE_LIKE = re.compile("[A-Za-z_].*[=(]")


def _line_no(text: str, pos: int) -> int:
    return text.count(chr(10), 0, pos) + 1


def _squash(text: str) -> str:
    return " ".join(str(text).split())


def _code_lines(files: dict[str, str]) -> set[str]:
    """소스 파일들에서 뜻이 있는 코드 줄(공백 정규화)을 모은다. 주석, import, 짧은 줄은 뺀다."""
    out: set[str] = set()
    for path, content in files.items():
        if not path.endswith(CODE_SUFFIXES):
            continue
        for line in content.split(chr(10)):
            n = _squash(line)
            if len(n) >= 16 and not n.startswith(NOT_CODE_PREFIXES) and CODE_LIKE.search(n):
                out.add(n)
    return out


def _tail_probability(probs: list[float], k: int) -> float:
    """독립 시행별 성공 확률이 probs일 때 성공이 k번 이상일 확률."""
    dist = [1.0]
    for p in probs:
        nxt = [0.0] * (len(dist) + 1)
        for i, v in enumerate(dist):
            nxt[i] += v * (1 - p)
            nxt[i + 1] += v * p
        dist = nxt
    return sum(dist[k:])


H2 = re.compile(r"^## +(.+?)\s*$", re.MULTILINE)
FENCE = re.compile(r"^```.*?^```[ \t]*$", re.MULTILINE | re.DOTALL)
JAVA_TEST = re.compile(r"@Test\b")
JAVA_DISPLAY = re.compile(r"@DisplayName\s*\(")
RUST_TEST_FN = re.compile(r"((?:^[ \t]*///[^\n]*\n)*)(?:^[ \t]*#\[(?!test\])[^\n]*\]\s*\n)*^[ \t]*#\[test\]\s*\n(?:^[ \t]*#\[[^\n]*\]\s*\n)*^[ \t]*fn\s+(\w+)", re.MULTILINE)


@dataclass
class Issue:
    level: str  # error | warning
    path: str
    message: str

    def to_dict(self) -> dict:
        return {"level": self.level, "path": self.path, "message": self.message}


class Validator:
    def __init__(self, repo: ContentRepository):
        self.repo = repo
        self.root = repo.root
        self.issues: list[Issue] = []
        self._registry, self._schemas = self._load_schemas()

    # ── 기반 ──
    def _load_schemas(self):
        schemas = {}
        registry = Registry()
        for p in sorted((self.root / "schemas").glob("*.schema.json")):
            doc = json.loads(p.read_text(encoding="utf-8"))
            schemas[p.name] = doc
            registry = registry.with_resource(doc.get("$id", p.name), Resource.from_contents(doc))
        return registry, schemas

    def _rel(self, path: Path | str) -> str:
        try:
            return Path(path).resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return str(path)

    def err(self, path, message: str) -> None:
        self.issues.append(Issue("error", self._rel(path), message))

    def warn(self, path, message: str) -> None:
        self.issues.append(Issue("warning", self._rel(path), message))

    def schema(self, doc, name: str, path) -> bool:
        if name not in self._schemas:
            self.err(path, f"스키마 파일이 없다: {name}")
            return False
        clean = {k: v for k, v in doc.items() if not k.startswith("_")} if isinstance(doc, dict) else doc
        validator = Draft202012Validator(self._schemas[name], registry=self._registry)
        ok = True
        for e in sorted(validator.iter_errors(clean), key=lambda e: list(map(str, e.absolute_path))):
            loc = "/".join(str(x) for x in e.absolute_path) or "(root)"
            self.err(path, f"스키마 위반 [{loc}]: {e.message[:240]}")
            ok = False
        return ok

    # ── 전체 ──
    def run(self, unit: str | None = None) -> list[Issue]:
        repo = self.repo
        for msg in repo.load_errors:
            norm = msg.replace("\\", "/")
            if unit and f"/{unit}/" not in norm and not norm.endswith(f"/{unit}"):
                # 다른 단원의 로드 오류는 단원 한정 검사에서 제외한다 (교육과정 파일 오류는 항상 보고)
                if "units/" in norm:
                    continue
            self.err("", f"로드 오류: {msg}")
        units = [repo.units[unit]] if unit and unit in repo.units else ([] if unit else list(repo.units.values()))
        if unit and unit not in repo.units:
            self.err(f"units/{unit}", f"제작된 단원을 찾을 수 없다: {unit}")
        for u in units:
            self.check_unit(u)
            self.check_question_reuse(u)
        if not unit:
            for aid, doc in repo.assessments.items():
                if "/units/" not in doc.get("_path", "").replace("\\", "/"):
                    self.check_assessment(doc)
            self.check_unique_ids()
            self.check_prerequisite_graph()
            self.check_tree_hygiene(self.root / "units")
            self.check_tree_hygiene(self.root / "assessments")
        else:
            for u in units:
                self.check_tree_hygiene(u.dir)
        return self.issues

    # ── 단원 ──
    def check_unit(self, unit) -> None:
        repo = self.repo
        path = unit.dir / "unit.yaml"
        meta = unit.meta
        self.schema(meta, "unit.schema.json", path)
        if unit.dir.name != unit.id:
            self.err(path, f"디렉터리 이름 {unit.dir.name}과 id {unit.id}가 다르다")
        plan = repo.unit_plans.get(unit.id)
        if not plan:
            self.err(path, f"교육과정 계획에 없는 단원: {unit.id}")
            return
        if plan.get("track") != meta.get("track") or unit.dir.parent.name != meta.get("track"):
            self.err(path, "track이 계획 또는 디렉터리와 다르다")
        for key in ("title", "summary", "objectives"):
            if meta.get(key) != plan.get(key):
                self.err(path, f"{key}가 교육과정 계획(units.yaml)과 다르다")
        plan_lessons = [l["id"] for l in plan.get("lessons") or []]
        if meta.get("lessons") != plan_lessons:
            self.err(path, f"lessons가 계획의 강의 목록과 다르다: 계획 {plan_lessons}")
        plan_exercises = sorted(e for e, p in repo.exercise_plans.items() if p["unit"] == unit.id)
        if sorted(meta.get("exercises") or []) != plan_exercises:
            self.err(path, f"exercises가 계획의 문제 목록과 다르다: 계획 {len(plan_exercises)}개")
        for lid in meta.get("lessons") or []:
            if lid not in repo.lessons:
                self.err(path, f"강의가 제작되지 않았다: {lid}")
        for eid in meta.get("exercises") or []:
            if eid not in repo.exercises:
                self.err(path, f"문제가 제작되지 않았다: {eid}")
        for kind in ("pre", "post"):
            aid = (meta.get("assessments") or {}).get(kind)
            if aid and aid not in repo.assessments:
                self.err(path, f"단원 평가가 제작되지 않았다: {aid}")
        for lesson in repo.unit_lessons(unit.id):
            self.check_lesson(lesson)
        for ex in repo.unit_exercises(unit.id):
            self.check_exercise(ex)
        pre = repo.assessments.get(f"{unit.id}-PRE")
        post = repo.assessments.get(f"{unit.id}-POST")
        for doc in (pre, post):
            if doc:
                self.check_assessment(doc)
        if pre and post:
            pre_prompts = {" ".join(q.get("prompt", "").split()) for q in pre.get("questions", [])}
            for q in post.get("questions", []):
                if " ".join(q.get("prompt", "").split()) in pre_prompts:
                    self.err(post["_path"], f"사전 진단과 같은 문항을 재사용했다: {q.get('id')}")
        # 해당 디렉터리에 계획에 없는 항목이 있는지
        for d in (unit.dir / "lessons").glob("*") if (unit.dir / "lessons").is_dir() else []:
            if d.is_dir() and d.name not in plan_lessons:
                self.err(d, "계획에 없는 강의 디렉터리")
        for d in (unit.dir / "exercises").glob("*") if (unit.dir / "exercises").is_dir() else []:
            if d.is_dir() and d.name not in plan_exercises:
                self.err(d, "계획에 없는 문제 디렉터리")

    # ── 강의 ──
    def check_lesson(self, lesson: Lesson) -> None:
        repo = self.repo
        path = lesson.dir / "lesson.md"
        meta = lesson.meta
        if not meta:
            self.err(path, "YAML front matter가 없다")
            return
        self.schema(meta, "lesson.schema.json", path)
        if lesson.dir.name != meta.get("id"):
            self.err(path, f"디렉터리 이름 {lesson.dir.name}과 id {meta.get('id')}가 다르다")
        if meta.get("unit") != lesson.unit:
            self.err(path, "unit이 소속 단원 디렉터리와 다르다")
        plan = repo.lesson_plans.get(lesson.id)
        if not plan:
            self.err(path, f"계획에 없는 강의: {lesson.id}")
        elif plan.get("title") != meta.get("title"):
            self.err(path, f"title이 계획과 다르다: 계획 '{plan.get('title')}'")
        unit_plan = repo.unit_plans.get(lesson.unit, {})
        order = [l["id"] for l in unit_plan.get("lessons") or []]
        if lesson.id in order and meta.get("order") != order.index(lesson.id) + 1:
            self.err(path, f"order가 계획상 순서({order.index(lesson.id) + 1})와 다르다")
        body = lesson.body
        headings = [h.strip() for h in H2.findall(FENCE.sub("", body))]
        missing = [h for h in REQUIRED_H2 if h not in headings]
        if missing:
            self.err(path, f"필수 H2 제목 누락: {missing}")
        else:
            positions = [headings.index(h) for h in REQUIRED_H2]
            if positions != sorted(positions):
                self.err(path, "필수 H2 제목의 순서가 규격과 다르다")
        extra = [h for h in headings if h not in REQUIRED_H2]
        if extra:
            self.err(path, f"규격에 없는 H2 제목: {extra} (세부 구분은 H3를 쓴다)")
        if len(body) < 3500:
            self.err(path, f"본문이 지나치게 짧다 ({len(body)}자)")
        elif len(body) < 6000:
            self.warn(path, f"본문이 권장 분량(6,000자)보다 짧다 ({len(body)}자)")
        if "```mermaid" not in body:
            self.warn(path, "Mermaid 도식이 없다 (메모리 구조·참조·알고리즘·소유권 등을 다루는 강의는 필수)")
        details = body.count("<details>")
        if details < 3:
            self.err(path, f"자기 설명 확인 문제의 모범 설명(<details>)이 3개 미만이다 ({details}개)")
        if body.count("<details>") != body.count("</details>"):
            self.err(path, "<details> 태그의 열고 닫는 수가 다르다")
        # 예제
        declared = meta.get("examples") or []
        used = EXAMPLE_DIRECTIVE.findall(body)
        dirs = sorted(lesson.examples)
        for xid in used:
            if xid not in lesson.examples:
                self.err(path, f"본문이 존재하지 않는 예제를 참조한다: {xid}")
        if sorted(declared) != dirs:
            self.err(path, f"front matter의 examples와 examples/ 디렉터리가 다르다: 선언 {sorted(declared)}, 디렉터리 {dirs}")
        for xid in declared:
            if xid not in used:
                self.err(path, f"예제가 본문에서 사용되지 않았다: {{{{example:{xid}}}}} 지시문 없음")
        if len(set(used)) != len(used):
            self.warn(path, "같은 예제를 본문에서 두 번 이상 참조한다")
        if "{{example:" in EXAMPLE_DIRECTIVE.sub("", body):
            self.err(path, "{{example:ID}} 지시문은 한 줄을 단독으로 차지해야 한다")
        kinds = [x.meta.get("kind") for x in lesson.examples.values()]
        if kinds.count("runnable") < 2:
            self.err(path, f"runnable 예제가 2개 미만이다 ({kinds.count('runnable')}개)")
        if not any(k in ("compile_error", "runtime_error") for k in kinds):
            self.err(path, "오류 예제(compile_error 또는 runtime_error)가 없다")
        language = unit_plan.get("track")
        for i, (xid, ex) in enumerate(sorted(lesson.examples.items()), 1):
            xpath = ex.dir / "example.yaml"
            self.schema(ex.meta, "example.schema.json", xpath)
            if ex.dir.name != xid:
                self.err(xpath, f"디렉터리 이름 {ex.dir.name}과 id {xid}가 다르다")
            if not xid.startswith(lesson.id + "-X"):
                self.err(xpath, f"예제 ID는 {lesson.id}-X## 형식이어야 한다")
            elif xid != f"{lesson.id}-X{i:02d}":
                self.err(xpath, f"예제 번호는 01부터 빈틈없이 매긴다: {lesson.id}-X{i:02d} 기대")
            if ex.meta.get("language") != language:
                self.err(xpath, f"language가 트랙({language})과 다르다")
            files = ex.files()
            for f in ex.meta.get("files", []):
                if f not in files:
                    self.err(xpath, f"files에 나열된 파일이 없다: {f}")
            entry = "Main.java" if language == "java" else "main.rs"
            if entry not in ex.meta.get("files", []):
                self.err(xpath, f"진입점 파일 {entry}가 files에 없다")
        # 관련 항목과 선수 학습
        for eid in meta.get("related_exercises") or []:
            if eid not in repo.exercise_plans:
                self.err(path, f"related_exercises가 계획에 없는 문제를 가리킨다: {eid}")
        self._check_prerequisites(path, lesson.id, lesson.unit, meta.get("prerequisites") or [])
        self._check_links(path, body)
        related_section = body.split("## 관련 실습")[-1].split("\n## ")[0] if "## 관련 실습" in body else ""
        for eid in meta.get("related_exercises") or []:
            if f"(exercise:{eid})" not in related_section:
                self.err(path, f"'관련 실습' 절에 {eid} 링크가 없다")

    # ── 문제 ──
    def check_exercise(self, ex: Exercise) -> None:
        repo = self.repo
        path = ex.dir / "exercise.yaml"
        meta = ex.meta
        if not self.schema(meta, "exercise.schema.json", path):
            return
        if ex.dir.name != ex.id:
            self.err(path, f"디렉터리 이름 {ex.dir.name}과 id {ex.id}가 다르다")
        if meta.get("unit") != ex.unit:
            self.err(path, "unit이 소속 단원 디렉터리와 다르다")
        track = repo.unit_plans.get(ex.unit, {}).get("track")
        if meta.get("language") != track:
            self.err(path, f"language가 트랙({track})과 다르다")
        plan = repo.exercise_plans.get(ex.id)
        mode = meta["grading"]["mode"]
        if not plan:
            self.err(path, f"계획에 없는 문제: {ex.id}")
        else:
            for key in ("title", "type", "level", "unit"):
                if plan.get(key) != meta.get(key):
                    self.err(path, f"{key}가 계획과 다르다: 계획 {plan.get(key)!r}, 실제 {meta.get(key)!r}")
            if plan.get("grading_mode") != mode:
                self.err(path, f"채점 방식이 계획과 다르다: 계획 {plan.get('grading_mode')}, 실제 {mode}")
            state = meta["starter"]["state"]
            if state not in PLAN_STARTER_TO_STATE.get(plan.get("starter"), {state}):
                self.err(path, f"시작 코드 상태 {state}가 계획의 {plan.get('starter')}와 맞지 않는다")
        expected_runtime = {"java": "java17", "rust": "rust1.96"}.get(meta.get("language"))
        runtime = meta["environment"]["runtime"]
        if mode == "quiz":
            if runtime != "none":
                self.err(path, "quiz 문제의 environment.runtime은 none이어야 한다")
        elif runtime != expected_runtime:
            self.err(path, f"environment.runtime이 {expected_runtime}이어야 한다")
        for lid in meta.get("related_lessons") or []:
            if repo.lesson_plans.get(lid, {}).get("unit") != ex.unit:
                self.err(path, f"related_lessons가 같은 단원의 강의가 아니다: {lid}")
        self._check_prerequisites(path, ex.id, ex.unit, meta.get("prerequisites") or [])
        # 공통 문서
        statement = ex.statement()
        if not statement.strip():
            self.err(ex.dir / "statement.md", "문제 명세가 없다")
        else:
            heads = [h.strip() for h in H2.findall(FENCE.sub("", statement))]
            missing = [h for h in STATEMENT_H2.get(mode, []) if h not in heads]
            if missing:
                self.err(ex.dir / "statement.md", f"필수 H2 제목 누락: {missing}")
            self._check_links(ex.dir / "statement.md", statement)
        hints = ex.hints()
        if len(hints) != 3 or any(len(h.strip()) < 15 for h in hints):
            self.err(ex.dir / "hints", "점진적 힌트 3개(hints/1.md, 2.md, 3.md)가 모두 내용을 가져야 한다")
        if len(ex.explanation().strip()) < 200:
            self.err(ex.dir / "explanation.md", "상세 해설이 없거나 지나치게 짧다 (200자 미만)")
        if len(ex.wrong_answers().strip()) < 150:
            self.err(ex.dir / "wrong-answers.md", "대표 오답 문서가 없거나 지나치게 짧다 (150자 미만)")
        for name in ("explanation.md", "wrong-answers.md"):
            self._check_links(ex.dir / name, ex._text(name))
        editable = ex.editable()
        state = meta["starter"]["state"]
        starter, solution = ex.starter_files(), ex.solution_files()
        if mode != "quiz":
            self._check_hint_leak(ex, hints, starter, solution)
        if mode == "quiz":
            quiz = ex.quiz()
            if quiz is None:
                self.err(ex.dir / "quiz.yaml", "quiz.yaml이 없다")
            elif self.schema(quiz, "quiz.schema.json", ex.dir / "quiz.yaml"):
                self._check_questions(ex.dir / "quiz.yaml", quiz["questions"], id_prefix=None)
                self._check_choice_bias(ex.dir / "quiz.yaml", quiz["questions"])
                if not 3 <= len(quiz["questions"]) <= 6:
                    self.err(ex.dir / "quiz.yaml", f"퀴즈 문항은 3~6개여야 한다 ({len(quiz['questions'])}개)")
            if editable or state != "none":
                self.err(path, "quiz 문제는 files.editable이 비어 있고 starter.state가 none이어야 한다")
            for d in ("starter", "solution", "tests"):
                if (ex.dir / d).exists():
                    self.err(ex.dir / d, "quiz 문제에는 필요 없는 디렉터리다")
            return
        if mode == "rubric":
            if len(meta["grading"].get("rubric", [])) < 3:
                self.err(path, "rubric 방식은 루브릭 항목이 3개 이상이어야 한다")
            return
        if not editable:
            self.err(path, "files.editable이 비어 있다")
        for p in editable:
            if p not in solution:
                self.err(ex.dir / "solution", f"모범 답안에 편집 대상 파일이 없다: {p}")
            if state != "none" and p not in starter:
                self.err(ex.dir / "starter", f"시작 코드에 편집 대상 파일이 없다: {p}")
            if state == "none" and p in starter:
                self.err(ex.dir / "starter", f"starter.state가 none인데 시작 코드가 있다: {p}")
        for p in ex.readonly():
            if p not in starter:
                self.err(ex.dir / "starter", f"읽기 전용 제공 파일이 없다: {p}")
        entry = {"java": "Main.java", "rust": "src/main.rs"}[meta["language"]]
        provided = editable + ex.readonly()
        # Java 진입점은 기본 패키지의 Main.java이거나 패키지 디렉터리 안의 Main.java다 (app/Main.java → app.Main)
        has_entry = entry in provided or (meta["language"] == "java" and any(p.endswith("/Main.java") for p in provided))
        if mode == "stdio" and not has_entry:
            self.err(path, f"stdio 문제는 진입점 {entry}가 필요하다")
        if mode == "unit_test" and meta["language"] == "rust" and "src/lib.rs" not in editable + ex.readonly():
            self.err(path, "Rust unit_test 문제는 src/lib.rs가 필요하다")
        if mode in ("unit_test", "stdio"):
            for group in ("public", "hidden"):
                self._check_tests(ex, group, mode)
            if len(meta.get("mutants", [])) < 2:
                self.err(path, "대표 오답·변이 구현(mutants)이 2개 이상 필요하다")
        if mode == "test_quality":
            if not ex.reference_files():
                self.err(ex.dir / "reference", "test_quality 문제는 reference/에 올바른 구현이 필요하다")
            for p in editable:
                self._check_test_source(ex.dir / "solution" / p, solution.get(p, ""), meta["language"])
        for m in meta.get("mutants", []):
            files = (ex.dir / m["path"])
            if not files.is_dir() or not any(files.rglob("*.*")):
                self.err(files, f"변이 {m['id']}의 파일이 없다")
            if m["id"] not in ex.wrong_answers():
                self.warn(ex.dir / "wrong-answers.md", f"대표 오답 문서가 변이 {m['id']}를 언급하지 않는다")
        ids = [m["id"] for m in meta.get("mutants", [])]
        if len(ids) != len(set(ids)):
            self.err(path, "변이 ID가 중복된다")
        for check in meta["grading"].get("static_checks", []):
            try:
                re.compile(check["pattern"])
            except re.error as e:
                self.err(path, f"static_checks.{check['id']}의 정규식이 잘못되었다: {e}")
            if check["type"] == "max_count" and "max" not in check:
                self.err(path, f"static_checks.{check['id']}: max_count에는 max가 필요하다")

    def _check_tests(self, ex: Exercise, group: str, mode: str) -> None:
        rel = ex.meta.get("tests", {}).get(group)
        directory = ex.dir / rel if rel else None
        if not directory or not directory.is_dir():
            self.err(ex.dir / "tests" / group, f"{group} 테스트 디렉터리가 없다")
            return
        if mode == "stdio":
            ins = sorted(directory.glob("*.in"))
            if not ins:
                self.err(directory, "테스트 케이스(.in)가 없다")
            for inp in ins:
                if not inp.with_suffix(".out").is_file():
                    self.err(inp, "짝이 되는 .out 파일이 없다")
                if not re.fullmatch(r"\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*", inp.stem):
                    self.err(inp, "케이스 이름은 NN-설명(영어 kebab-case) 형식이어야 한다")
                if inp.stat().st_size > 4 * 1024 * 1024:
                    self.err(inp, "입력 파일이 4MB를 넘는다")
            for out in directory.glob("*.out"):
                if not out.with_suffix(".in").is_file():
                    self.err(out, "짝이 되는 .in 파일이 없다")
            return
        files = ex.test_files(group)
        suffix = ".java" if ex.language == "java" else ".rs"
        sources = {p: c for p, c in files.items() if p.endswith(suffix)}
        if not sources:
            self.err(directory, f"테스트 소스({suffix})가 없다")
        for p, content in sources.items():
            if ex.language == "java":
                want = "PublicTest.java" if group == "public" else "HiddenTest.java"
                if not p.endswith(want):
                    self.err(directory / p, f"{group} 테스트 클래스 이름은 ...{want[:-5]}로 끝나야 한다")
            self._check_test_source(directory / p, content, ex.language)

    def _check_test_source(self, path: Path, content: str, language: str) -> None:
        if not content.strip():
            self.err(path, "테스트 소스가 비어 있다")
            return
        if language == "java":
            tests = len(JAVA_TEST.findall(content))
            names = len(JAVA_DISPLAY.findall(content))
            if tests == 0:
                self.err(path, "@Test 메서드가 없다")
            elif names < tests:
                self.err(path, f"모든 테스트에 한국어 @DisplayName이 필요하다 (@Test {tests}개, @DisplayName {names}개)")
        else:
            found = RUST_TEST_FN.findall(content)
            if not found:
                self.err(path, "#[test] 함수가 없다")
            for doc, name in found:
                if not doc.strip():
                    self.err(path, f"테스트 함수 {name} 위에 /// 한국어 설명 주석이 필요하다")

    # ── 평가 ──
    def check_assessment(self, doc: dict) -> None:
        path = doc.get("_path", doc.get("id", ""))
        if not self.schema(doc, "assessment.schema.json", path):
            return
        aid = doc["id"]
        if Path(path).stem != aid:
            self.err(path, f"파일 이름과 id {aid}가 다르다")
        questions = doc["questions"]
        self._check_questions(path, questions, id_prefix=f"{aid}-Q")
        self._check_choice_bias(path, questions)
        kind = doc["kind"]
        if kind in ("unit_pre", "unit_post"):
            lo, hi = (5, 8) if kind == "unit_pre" else (8, 12)
            if not lo <= len(questions) <= hi:
                self.err(path, f"{kind} 문항 수는 {lo}~{hi}개여야 한다 ({len(questions)}개)")
            if not aid.startswith(doc.get("unit", "")):
                self.err(path, "id와 unit이 맞지 않는다")
            for q in questions:
                if q.get("unit") != doc.get("unit"):
                    self.err(path, f"{q['id']}: unit은 {doc.get('unit')}이어야 한다")
        if kind == "diagnostic":
            covers = doc.get("covers") or []
            for u in covers:
                if u not in self.repo.unit_plans:
                    self.err(path, f"covers가 존재하지 않는 단원을 가리킨다: {u}")
                elif self.repo.unit_plans[u].get("track") != doc.get("track") and doc.get("track") != "all":
                    self.err(path, f"covers의 {u}가 track {doc.get('track')}에 속하지 않는다")
            counts = {u: 0 for u in covers}
            for q in questions:
                if q.get("unit") not in counts:
                    self.err(path, f"{q['id']}: unit이 covers에 없다 ({q.get('unit')})")
                else:
                    counts[q["unit"]] += 1
            for u, n in counts.items():
                if n < 2:
                    self.err(path, f"진단 평가는 단원마다 2문항 이상 필요하다: {u} {n}문항")
            th = doc.get("thresholds") or {}
            if th and not th["review"] < th["mastered"]:
                self.err(path, "thresholds.review는 thresholds.mastered보다 작아야 한다")
        for q in questions:
            self._check_links(path, q.get("prompt", "") + "\n" + q.get("explanation", ""))

    def _check_questions(self, path, questions: list[dict], id_prefix: str | None) -> None:
        seen: set[str] = set()
        for i, q in enumerate(questions, 1):
            qid = q["id"]
            if qid in seen:
                self.err(path, f"문항 ID 중복: {qid}")
            seen.add(qid)
            want = f"{id_prefix}{i:02d}" if id_prefix else f"Q{i}"
            if qid != want:
                self.err(path, f"문항 ID는 순서대로 {want}이어야 한다 (실제 {qid})")
            if q["type"] in ("single", "multi"):
                opts = [o["id"] for o in q.get("options", [])]
                if len(opts) != len(set(opts)):
                    self.err(path, f"{qid}: 선택지 ID 중복")
                if len(opts) < 3:
                    self.warn(path, f"{qid}: 선택지가 3개 미만이다")
                for a in q["answer"]:
                    if a not in opts:
                        self.err(path, f"{qid}: 정답 {a}가 선택지에 없다")
                if len(set(q["answer"])) != len(q["answer"]):
                    self.err(path, f"{qid}: 정답이 중복된다")
                if q["type"] == "multi" and len(q["answer"]) == len(opts):
                    self.warn(path, f"{qid}: 모든 선택지가 정답이다")
                texts = [" ".join(o["text"].split()) for o in q.get("options", [])]
                if len(texts) != len(set(texts)):
                    self.err(path, f"{qid}: 내용이 같은 선택지가 있다")
            if PLACEHOLDER.search(q.get("prompt", "") + q.get("explanation", "")):
                self.err(path, f"{qid}: 자리 표시자 문구가 남아 있다")

    def _check_choice_bias(self, path, questions: list[dict]) -> None:
        """선택지 길이나 정답 위치로 정답을 추측할 수 있는 편향을 찾는다.

        단일 선택 문항이 4개 이상인 파일에서, 정답이 유일하게 가장 긴 선택지인 문항 수와 정답이 가장 많이 몰린 위치의
        문항 수가 무작위 배치에서 나올 확률을 계산한다. 1% 미만이면 오류, 5% 미만이면 경고다.
        """
        probs: list[float] = []
        longest = 0
        positions: dict[int, int] = {}
        for q in questions:
            opts = q.get("options") or []
            answer = q.get("answer") or []
            if q.get("type") != "single" or len(opts) < 3 or len(answer) != 1:
                continue
            lengths = {o["id"]: len(_squash(o["text"])) for o in opts}
            if answer[0] not in lengths:
                continue
            probs.append(1 / len(opts))
            if lengths[answer[0]] > max(v for k, v in lengths.items() if k != answer[0]):
                longest += 1
            idx = [o["id"] for o in opts].index(answer[0])
            positions[idx] = positions.get(idx, 0) + 1
        n = len(probs)
        if n < 4:
            return
        p_len = _tail_probability(probs, longest)
        top_idx, top = max(positions.items(), key=lambda kv: kv[1])
        p_pos = min(1.0, round(1 / min(probs)) * _tail_probability(probs, top))
        for p, message in (
            (p_len, f"정답이 가장 긴 선택지인 문항이 단일 선택 {n}개 중 {longest}개다. 선택지 길이로 정답을 추측할 수 있다"),
            (p_pos, f"정답이 {top_idx + 1}번째 선택지에 몰려 있다 (단일 선택 {n}개 중 {top}개). 정답 위치로 추측할 수 있다"),
        ):
            if p < 0.01:
                self.err(path, f"{message} (무작위라면 이럴 확률 {p:.1%})")
            elif p < 0.05:
                self.warn(path, f"{message} (무작위라면 이럴 확률 {p:.1%})")

    def check_question_reuse(self, unit) -> None:
        """한 단원의 퀴즈와 다른 퀴즈·사전 진단·사후 평가 사이에 같은 문항(지문과 선택지가 같음)을 다시 쓰지 않았는지 본다."""
        sources: list[tuple[str, list[dict]]] = []
        for ex in self.repo.exercises.values():
            if ex.unit == unit.id:
                quiz = ex.quiz() if (ex.dir / "quiz.yaml").is_file() else None
                if isinstance(quiz, dict) and isinstance(quiz.get("questions"), list):
                    sources.append((self._rel(ex.dir / "quiz.yaml"), quiz["questions"]))
        for doc in self.repo.assessments.values():
            if doc.get("unit") == unit.id and doc.get("kind") in ("unit_pre", "unit_post") and isinstance(doc.get("questions"), list):
                sources.append((self._rel(doc.get("_path", doc.get("id", ""))), doc["questions"]))
        seen: dict[str, tuple[str, str]] = {}
        for where, questions in sorted(sources, key=lambda x: x[0]):
            for q in questions:
                if not isinstance(q, dict) or "prompt" not in q:
                    continue
                key = _squash(q["prompt"]) + " || " + " | ".join(sorted(_squash(o.get("text", "")) for o in q.get("options") or []))
                first = seen.get(key)
                # 사전 진단과 사후 평가 사이의 재사용은 check_unit이 따로 보고한다. 여기서는 퀴즈가 낀 경우만 본다
                if first and first[0] != where and "quiz.yaml" in (first[0] + where):
                    self.err(where, f"{q.get('id')}: {first[0]}의 {first[1]}과 같은 문항이다 (퀴즈, 사전 진단, 사후 평가 사이에 문항을 다시 쓰지 않는다)")
                else:
                    seen.setdefault(key, (where, str(q.get("id"))))

    def _check_hint_leak(self, ex: Exercise, hints: list[str], starter: dict[str, str], solution: dict[str, str]) -> None:
        """힌트가 모범 답안에만 있는 코드 줄을 그대로 담고 있는지 본다.

        1·2단계 힌트는 한 줄이라도 오류다. 3단계는 답안 고유 코드의 절반 이상(3줄 이상)이면 오류, 그보다 적으면 경고다.
        """
        only = _code_lines(solution) - _code_lines(starter)
        if len(only) < 3 or len(hints) != 3:
            return
        for i, hint in enumerate(hints, 1):
            hit = sorted(only & {_squash(line) for line in hint.split(chr(10))})
            if not hit:
                continue
            path = ex.dir / "hints" / f"{i}.md"
            sample = hit[0][:60]
            if i < 3:
                self.err(path, f"{i}단계 힌트가 모범 답안에만 있는 코드 줄을 그대로 담고 있다: {sample}")
            elif len(hit) >= 3 and len(hit) * 2 >= len(only):
                self.err(path, f"3단계 힌트가 모범 답안 고유 코드 {len(only)}줄 중 {len(hit)}줄을 그대로 담고 있다 (완성 코드를 주지 않는다)")
            else:
                self.warn(path, f"3단계 힌트가 모범 답안에만 있는 코드 줄 {len(hit)}개를 그대로 담고 있다 (핵심 판단을 노출하지 않는지 확인): {sample}")

    # ── 공통 검사 ──
    def _ancestor_units(self, unit_id: str) -> set[str]:
        seen: set[str] = set()
        stack = list(self.repo.unit_plans.get(unit_id, {}).get("prerequisites") or [])
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            stack += self.repo.unit_plans.get(u, {}).get("prerequisites") or []
        return seen

    def _unit_of(self, item_id: str) -> str:
        return item_id.split("-")[0]

    def _check_prerequisites(self, path, item_id: str, unit_id: str, prereqs: list[str]) -> None:
        known = self.repo.known_ids()
        ancestors = self._ancestor_units(unit_id)
        for p in prereqs:
            if p not in known:
                self.err(path, f"존재하지 않는 선수 학습 ID: {p}")
                continue
            if p == item_id:
                self.err(path, "자기 자신을 선수 학습으로 가질 수 없다")
            pu = self._unit_of(p)
            if pu == unit_id:
                if p == unit_id:
                    self.err(path, f"소속 단원 {unit_id} 자체를 선수 학습으로 가질 수 없다")
            elif pu not in ancestors:
                self.err(path, f"선수 학습 {p}는 이 단원의 선수 단원 범위({sorted(ancestors)})에 없다")

    def _check_links(self, path, text: str) -> None:
        known = self.repo.known_ids()
        for kind, target in INTERNAL_LINK.findall(text or ""):
            if target not in known:
                self.err(path, f"내부 링크가 존재하지 않는 ID를 가리킨다: {kind}:{target}")
            else:
                actual = "unit" if re.fullmatch(r"[JR]\d{2}", target) else ("lesson" if "-L" in target else "exercise")
                if actual != kind:
                    self.err(path, f"내부 링크의 종류가 ID와 맞지 않는다: {kind}:{target}")
        for m in re.finditer(r"\]\(((?!https?://|lesson:|exercise:|unit:|#|mailto:)[^)\s]+)\)", FENCE.sub("", text or "")):
            self.err(path, f"허용되지 않는 링크 형식: ({m.group(1)}) — 내부 링크는 lesson:/exercise:/unit: 형식만 쓴다")

    def check_unique_ids(self) -> None:
        repo = self.repo
        seen: dict[str, str] = {}
        def add(i: str, where: str) -> None:
            if i in seen:
                self.err(where, f"ID 중복: {i} ({seen[i]})")
            seen[i] = where
        for u in repo.unit_plans:
            add(u, "curriculum")
        for l in repo.lesson_plans:
            add(l, "curriculum")
        for e in repo.exercise_plans:
            add(e, "curriculum")
        for group in ("projects", "assessments", "supplements"):
            for item in repo.program.get(group) or []:
                add(item["id"], "program.yaml")
        for x in repo.examples:
            add(x, "examples")
        planned_assessments = {a["id"] for a in repo.program.get("assessments") or []}
        for aid, doc in repo.assessments.items():
            if aid not in planned_assessments and not re.fullmatch(r"[JR]\d{2}-(PRE|POST)", aid):
                self.err(doc.get("_path", aid), f"program.yaml의 평가 계획에 없는 평가: {aid}")
            for q in doc.get("questions") or []:
                add(q.get("id", ""), doc.get("_path", aid))

    def check_prerequisite_graph(self) -> None:
        """단원·강의·문제 전체의 선수 학습 관계가 비순환인지 검사한다."""
        repo = self.repo
        graph: dict[str, list[str]] = {}
        for uid, plan in repo.unit_plans.items():
            graph[uid] = list(plan.get("prerequisites") or [])
        for lid, lesson in repo.lessons.items():
            graph[lid] = list(lesson.meta.get("prerequisites") or [])
        for eid, ex in repo.exercises.items():
            graph[eid] = list(ex.meta.get("prerequisites") or [])
        state: dict[str, int] = {}

        def visit(node: str, trail: list[str]) -> None:
            state[node] = 1
            for nxt in graph.get(node, []):
                if nxt not in graph:
                    continue
                if state.get(nxt) == 1:
                    cycle = trail[trail.index(nxt):] + [nxt] if nxt in trail else [node, nxt]
                    self.err("", f"선수 학습 관계에 순환이 있다: {' → '.join(cycle)}")
                elif state.get(nxt) is None:
                    visit(nxt, trail + [nxt])
            state[node] = 2

        for node in graph:
            if state.get(node) is None:
                visit(node, [node])

    def check_tree_hygiene(self, directory: Path) -> None:
        """빈 파일, 자리 표시자, 민감 정보, 줄바꿈을 검사한다."""
        if not directory.is_dir():
            return
        for p in sorted(directory.rglob("*")):
            if not p.is_file():
                continue
            if p.stat().st_size == 0:
                self.err(p, "빈 파일")
                continue
            if p.suffix.lower() not in {".md", ".yaml", ".yml", ".java", ".rs", ".in", ".out", ".txt"}:
                self.warn(p, f"예상하지 못한 파일 형식: {p.suffix}")
                continue
            if p.stat().st_size > 4 * 1024 * 1024:
                self.err(p, "파일이 4MB를 넘는다")
                continue
            if p.suffix in (".in", ".out") and p.stat().st_size > 64 * 1024:
                continue  # 대규모 테스트 데이터는 내용 검사를 생략한다
            raw = p.read_bytes()
            if b"\r\n" in raw:
                self.err(p, "CRLF 줄바꿈이 있다 (LF로 저장한다)")
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                self.err(p, "UTF-8로 읽을 수 없다")
                continue
            stray = STRAY_CHARS.search(text)
            if stray:
                line_no = text.count("\n", 0, stray.start()) + 1
                self.err(p, f"{line_no}행: 제어 문자 또는 비문자 U+{ord(stray.group(0)):04X}가 있다 "
                            "(이스케이프 표기가 실제 문자로 바뀌어 저장되지 않았는지 확인한다)")
            for line_no, line in enumerate(text.split("\n"), 1):
                if PLACEHOLDER.search(line) and not PLACEHOLDER_OK.search(line):
                    self.err(p, f"{line_no}행: 자리 표시자 문구가 남아 있다: {line.strip()[:60]}")
                    break
            for pattern, label in SENSITIVE:
                m = pattern.search(text)
                if m:
                    self.err(p, f"{label}: {m.group(0)[:40]}")
            trace = HOST_PATH_TRACE.search(text)
            if trace:
                self.err(p, f"{_line_no(text, trace.start())}행: 제작 환경의 경로 흔적이 있다 ({trace.group(0)[:24]}). "
                            "인용한 출력은 cli run으로 플랫폼이 보여 주는 형태를 다시 받아 넣는다")
            panic = RUST_PANIC_NO_ID.search(text)
            if panic:
                self.err(p, f"{_line_no(text, panic.start())}행: panic 출력 인용에 스레드 번호가 없다 ({panic.group(0)[:40]}). "
                            "실제 출력은 thread 'main' (번호) panicked at 형태다. cli run 결과를 붙여 넣는다")


def validate(root: Path, unit: str | None = None) -> dict:
    repo = ContentRepository(root)
    issues = Validator(repo).run(unit)
    errors = [i.to_dict() for i in issues if i.level == "error"]
    warnings = [i.to_dict() for i in issues if i.level == "warning"]
    stats = {
        "units": len(repo.units), "lessons": len(repo.lessons), "examples": len(repo.examples),
        "exercises": len(repo.exercises), "assessments": len(repo.assessments),
    }
    return {"ok": not errors, "errors": errors, "warnings": warnings, "stats": stats}
