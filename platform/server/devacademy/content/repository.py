"""교육 콘텐츠 저장소 로더.

content/ 디렉터리의 YAML·Markdown 파일을 읽어 메모리 색인을 만든다. 웹 프레임워크에 의존하지 않으며
검증기(validate.py), 채점 CLI, API 서버가 모두 이 모듈을 통해 콘텐츠에 접근한다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from ..runner.grading import ExerciseBundle, StdioCase
from ..runner.sandbox import Limits

TEXT_SUFFIXES = {".java", ".rs", ".md", ".yaml", ".yml", ".txt", ".in", ".out", ".toml", ".json", ".csv", ".sql", ".properties", ".xml"}
FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", re.DOTALL)
EXAMPLE_DIRECTIVE = re.compile(r"^\{\{example:([A-Z0-9-]+)\}\}[ \t]*$", re.MULTILINE)
INTERNAL_LINK = re.compile(r"\]\((lesson|exercise|unit):([A-Za-z0-9-]+)\)")


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def read_tree(directory: Path) -> dict[str, str]:
    """디렉터리 아래의 텍스트 파일을 {상대 경로: 내용}으로 읽는다."""
    files: dict[str, str] = {}
    if not directory.is_dir():
        return files
    for p in sorted(directory.rglob("*")):
        if p.is_file() and (p.suffix.lower() in TEXT_SUFFIXES or p.suffix == ""):
            files[p.relative_to(directory).as_posix()] = read_text(p)
    return files


def parse_front_matter(text: str) -> tuple[dict, str]:
    m = FRONT_MATTER.match(text)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, m.group(2)


@dataclass
class Example:
    id: str
    meta: dict
    dir: Path

    def files(self) -> dict[str, str]:
        tree = read_tree(self.dir)
        ordered = {p: tree[p] for p in self.meta.get("files", []) if p in tree}
        return ordered


@dataclass
class Lesson:
    id: str
    unit: str
    meta: dict
    body: str
    dir: Path
    examples: dict[str, Example] = field(default_factory=dict)

    @property
    def title(self) -> str:
        return self.meta.get("title", self.id)


@dataclass
class Exercise:
    id: str
    unit: str
    meta: dict
    dir: Path

    @property
    def title(self) -> str:
        return self.meta.get("title", self.id)

    @property
    def language(self) -> str:
        return self.meta["language"]

    @property
    def mode(self) -> str:
        return self.meta["grading"]["mode"]

    def _text(self, name: str) -> str:
        p = self.dir / name
        return read_text(p) if p.is_file() else ""

    def statement(self) -> str:
        return self._text("statement.md")

    def explanation(self) -> str:
        return self._text("explanation.md")

    def wrong_answers(self) -> str:
        return self._text("wrong-answers.md")

    def hints(self) -> list[str]:
        return [self._text(f"hints/{i}.md") for i in (1, 2, 3) if (self.dir / "hints" / f"{i}.md").is_file()]

    def starter_files(self) -> dict[str, str]:
        return read_tree(self.dir / "starter")

    def solution_files(self) -> dict[str, str]:
        return read_tree(self.dir / "solution")

    def reference_files(self) -> dict[str, str]:
        return read_tree(self.dir / "reference")

    def editable(self) -> list[str]:
        return list(self.meta.get("files", {}).get("editable", []))

    def readonly(self) -> list[str]:
        return list(self.meta.get("files", {}).get("readonly", []))

    def initial_files(self) -> dict[str, str]:
        """학습자가 처음 받는 편집 대상 파일. 시작 코드가 없으면 빈 파일."""
        starter = self.starter_files()
        return {p: starter.get(p, "") for p in self.editable()}

    def test_files(self, group: str) -> dict[str, str]:
        rel = self.meta.get("tests", {}).get(group)
        return read_tree(self.dir / rel) if rel else {}

    def stdio_cases(self, group: str) -> list[StdioCase]:
        rel = self.meta.get("tests", {}).get(group)
        if not rel:
            return []
        directory = self.dir / rel
        cases = []
        for inp in sorted(directory.glob("*.in")):
            out = inp.with_suffix(".out")
            if out.is_file():
                cases.append(StdioCase(name=inp.stem, group=group, stdin=read_text(inp), expected=read_text(out)))
        return cases

    def mutants(self) -> list[dict]:
        return [{"id": m["id"], "description": m["description"], "files": read_tree(self.dir / m["path"])}
                for m in self.meta.get("mutants", [])]

    def quiz(self) -> dict | None:
        p = self.dir / "quiz.yaml"
        return load_yaml(p) if p.is_file() else None

    def limits(self) -> Limits:
        return Limits.for_language(self.language, self.meta.get("environment", {}).get("limits"))

    def bundle(self) -> ExerciseBundle:
        grading = self.meta["grading"]
        mode = grading["mode"]
        starter = self.starter_files()
        b = ExerciseBundle(
            id=self.id, language=self.language, mode=mode, limits=self.limits(),
            editable=self.editable(),
            readonly_files={p: starter[p] for p in self.readonly() if p in starter},
            compare=grading.get("compare", "lines"),
            pass_score=int(grading.get("pass_score", 100)),
            static_checks=list(grading.get("static_checks", [])),
            min_killed=grading.get("min_killed"),
        )
        if mode == "unit_test":
            b.tests_public = self.test_files("public")
            b.tests_hidden = self.test_files("hidden")
        elif mode == "stdio":
            b.cases = self.stdio_cases("public") + self.stdio_cases("hidden")
        elif mode == "test_quality":
            b.reference_files = self.reference_files()
            b.mutants = self.mutants()
        elif mode == "quiz":
            b.quiz = self.quiz()
        return b


@dataclass
class Unit:
    id: str
    track: str
    meta: dict
    dir: Path

    @property
    def title(self) -> str:
        return self.meta.get("title", self.id)


class ContentRepository:
    """content/ 전체의 메모리 색인."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.program: dict = {}
        self.tracks: dict[str, dict] = {}           # track → units.yaml 문서
        self.unit_plans: dict[str, dict] = {}       # 단원 ID → 계획
        self.exercise_plans: dict[str, dict] = {}   # 문제 ID → 계획
        self.lesson_plans: dict[str, dict] = {}     # 강의 ID → {id,title,summary,unit}
        self.units: dict[str, Unit] = {}            # 제작 완료 단원
        self.lessons: dict[str, Lesson] = {}
        self.examples: dict[str, Example] = {}
        self.exercises: dict[str, Exercise] = {}
        self.assessments: dict[str, dict] = {}
        self.load_errors: list[str] = []
        self.load()

    # ── 로드 ──
    def load(self) -> None:
        curr = self.root / "curriculum"
        self.program = self._safe_yaml(curr / "program.yaml") or {}
        for track in ("java", "rust"):
            doc = self._safe_yaml(curr / track / "units.yaml") or {}
            self.tracks[track] = doc
            for u in doc.get("units") or []:
                u = dict(u, track=track)
                self.unit_plans[u["id"]] = u
                for lesson in u.get("lessons") or []:
                    self.lesson_plans[lesson["id"]] = dict(lesson, unit=u["id"])
            plan = self._safe_yaml(curr / track / "exercise-plan.yaml") or {}
            for ex in plan.get("exercises") or []:
                self.exercise_plans[ex["id"]] = ex
        units_root = self.root / "units"
        for track in ("java", "rust"):
            tdir = units_root / track
            if not tdir.is_dir():
                continue
            for udir in sorted(p for p in tdir.iterdir() if p.is_dir()):
                self._load_unit(track, udir)
        adir = self.root / "assessments"
        if adir.is_dir():
            for p in sorted(adir.glob("*.yaml")):
                doc = self._safe_yaml(p)
                if doc and "id" in doc:
                    doc["_path"] = str(p)
                    self.assessments[doc["id"]] = doc

    def _safe_yaml(self, path: Path):
        if not path.is_file():
            self.load_errors.append(f"파일 없음: {path.relative_to(self.root)}")
            return None
        try:
            return load_yaml(path)
        except yaml.YAMLError as e:
            self.load_errors.append(f"YAML 구문 오류: {path.relative_to(self.root)}: {str(e)[:200]}")
            return None

    def _load_unit(self, track: str, udir: Path) -> None:
        meta = self._safe_yaml(udir / "unit.yaml")
        if not meta or "id" not in meta:
            return
        unit = Unit(id=meta["id"], track=track, meta=meta, dir=udir)
        self.units[unit.id] = unit
        ldir = udir / "lessons"
        if ldir.is_dir():
            for d in sorted(p for p in ldir.iterdir() if p.is_dir()):
                f = d / "lesson.md"
                if not f.is_file():
                    self.load_errors.append(f"lesson.md 없음: {d.relative_to(self.root)}")
                    continue
                try:
                    fm, body = parse_front_matter(read_text(f))
                except yaml.YAMLError as e:
                    self.load_errors.append(f"front matter 구문 오류: {f.relative_to(self.root)}: {str(e)[:200]}")
                    continue
                lesson = Lesson(id=fm.get("id", d.name), unit=unit.id, meta=fm, body=body, dir=d)
                edir = d / "examples"
                if edir.is_dir():
                    for x in sorted(p for p in edir.iterdir() if p.is_dir()):
                        xm = self._safe_yaml(x / "example.yaml")
                        if xm and "id" in xm:
                            ex = Example(id=xm["id"], meta=xm, dir=x)
                            lesson.examples[ex.id] = ex
                            self.examples[ex.id] = ex
                self.lessons[lesson.id] = lesson
        xdir = udir / "exercises"
        if xdir.is_dir():
            for d in sorted(p for p in xdir.iterdir() if p.is_dir()):
                em = self._safe_yaml(d / "exercise.yaml")
                if em and "id" in em:
                    self.exercises[em["id"]] = Exercise(id=em["id"], unit=unit.id, meta=em, dir=d)
        adir = udir / "assessments"
        if adir.is_dir():
            for p in sorted(adir.glob("*.yaml")):
                doc = self._safe_yaml(p)
                if doc and "id" in doc:
                    doc["_path"] = str(p)
                    self.assessments[doc["id"]] = doc

    # ── 조회 ──
    def track_units(self, track: str) -> list[dict]:
        return [self.unit_plans[u["id"]] for u in self.tracks.get(track, {}).get("units") or []]

    def unit_lessons(self, unit_id: str) -> list[Lesson]:
        unit = self.units.get(unit_id)
        if not unit:
            return []
        order = {lid: i for i, lid in enumerate(unit.meta.get("lessons", []))}
        items = [l for l in self.lessons.values() if l.unit == unit_id]
        return sorted(items, key=lambda l: (order.get(l.id, 999), l.id))

    def unit_exercises(self, unit_id: str) -> list[Exercise]:
        unit = self.units.get(unit_id)
        if not unit:
            return []
        order = {eid: i for i, eid in enumerate(unit.meta.get("exercises", []))}
        items = [e for e in self.exercises.values() if e.unit == unit_id]
        return sorted(items, key=lambda e: (order.get(e.id, 999), e.id))

    def known_ids(self) -> set[str]:
        """링크·선수 학습 대상으로 유효한 모든 ID (제작 완료 + 계획)."""
        ids = set(self.unit_plans) | set(self.lesson_plans) | set(self.exercise_plans)
        ids |= set(self.lessons) | set(self.exercises) | set(self.assessments)
        return ids

    def render_lesson_body(self, lesson: Lesson) -> str:
        """본문의 {{example:ID}} 지시문을 예제 소스와 기대 결과로 펼친다."""
        def expand(m: re.Match) -> str:
            ex = lesson.examples.get(m.group(1))
            if not ex:
                return f"> 예제 {m.group(1)}를 찾을 수 없다."
            return render_example_markdown(ex)
        return EXAMPLE_DIRECTIVE.sub(expand, lesson.body)


KIND_LABEL = {"runnable": "실행 예제", "compile_error": "컴파일 오류 예제", "runtime_error": "런타임 오류 예제"}


def render_example_markdown(ex: Example) -> str:
    """예제를 Markdown으로 표현한다 (검색 색인·내보내기용). 화면 표시는 프런트엔드가 examples 배열로 직접 그린다."""
    meta = ex.meta
    lang = meta.get("language", "")
    kind = meta.get("kind", "runnable")
    lines = [f"**{KIND_LABEL.get(kind, kind)} {ex.id}** · {meta.get('title', '')}", ""]
    files = ex.files()
    for path, content in files.items():
        if len(files) > 1:
            lines += [f"`{path}`", ""]
        lines += [f"```{lang}", content.rstrip("\n"), "```", ""]
    expected = meta.get("expected", {})
    if meta.get("stdin"):
        lines += ["표준 입력:", "", "```text", meta["stdin"].rstrip("\n"), "```", ""]
    if kind == "runnable":
        lines += ["실행 결과:", "", "```text", (expected.get("stdout") or "").rstrip("\n"), "```", ""]
    else:
        label = "컴파일러 출력에 나타나는 핵심 문구" if kind == "compile_error" else "표준 오류에 나타나는 핵심 문구"
        lines += [f"{label}: " + ", ".join(f"`{s}`" for s in expected.get("error_contains", [])), ""]
    lines += ["</div>", ""]
    return "\n".join(lines)
