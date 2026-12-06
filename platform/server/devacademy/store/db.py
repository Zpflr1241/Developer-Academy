"""학습자 데이터 저장소 (SQLite 파일 하나).

연결 관리
    요청마다 짧게 연결을 열고 닫는다(sqlite3 연결은 스레드 간에 공유하지 않는다).
    WAL 모드라 읽기는 쓰기와 동시에 진행되고, 쓰기는 프로세스 안의 잠금으로 직렬화한 뒤
    BEGIN IMMEDIATE 트랜잭션으로 수행한다. 다른 프로세스(백업 CLI)와의 경합은 busy_timeout으로 기다린다.
"""
from __future__ import annotations

import json
import sqlite3
import threading
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from .migrations import LEARNER_TABLES, SCHEMA_VERSION, current_version, migrate


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _loads(text: str | None):
    return json.loads(text) if text else None


@dataclass
class ExerciseRecord:
    attempts: int = 0                 # 통과 판정에 반영되는 제출 수
    best_score: int | None = None
    passed: bool = False
    independent: bool = False         # 힌트·해설 없이 통과한 제출이 있다
    last_at: str | None = None


@dataclass
class AssessmentRecord:
    attempts: int = 0
    last_score: int | None = None
    last_attempt_at: str | None = None
    last_result: dict | None = None
    kind: str | None = None
    unit_id: str | None = None


@dataclass
class LearnerSnapshot:
    """한 요청 동안 쓰는 학습 기록 요약. 단일 사용자라 전체를 한 번에 읽어도 작다."""

    lessons: dict[str, dict] = field(default_factory=dict)
    exercises: dict[str, ExerciseRecord] = field(default_factory=dict)
    submitted: set[str] = field(default_factory=set)          # 제출 기록(내부 오류 포함)이 있는 문제
    hints: dict[str, list[int]] = field(default_factory=dict)
    solutions: dict[str, dict] = field(default_factory=dict)
    assessments: dict[str, AssessmentRecord] = field(default_factory=dict)
    submissions_total: int = 0
    hints_total: int = 0
    last_activity_at: str | None = None

    def exercise(self, exercise_id: str) -> ExerciseRecord:
        return self.exercises.get(exercise_id) or ExerciseRecord()

    def exercise_status(self, exercise_id: str) -> str:
        rec = self.exercises.get(exercise_id)
        if rec and rec.passed:
            return "passed"
        if rec and rec.attempts:
            return "attempted"
        return "not_started"

    def lesson_completed(self, lesson_id: str) -> bool:
        return bool(self.lessons.get(lesson_id, {}).get("completed"))

    def lesson_touched(self, lesson_id: str) -> bool:
        row = self.lessons.get(lesson_id)
        return bool(row and (row.get("completed") or row.get("last_viewed_at")))

    def solution_unlocked(self, exercise_id: str) -> bool:
        return self.exercise(exercise_id).passed or exercise_id in self.solutions


class Store:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.RLock()
        conn = self._connect()
        try:
            conn.execute("PRAGMA journal_mode=WAL")
        finally:
            conn.close()
        with self.write() as conn:
            migrate(conn)

    # ── 연결 ──
    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30, isolation_level=None, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 30000")
        conn.execute("PRAGMA synchronous = NORMAL")
        return conn

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        conn = self._connect()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def write(self) -> Iterator[sqlite3.Connection]:
        """쓰기 트랜잭션 하나. 예외가 나면 전체를 되돌린다."""
        with self._write_lock:
            conn = self._connect()
            try:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    yield conn
                except BaseException:
                    if conn.in_transaction:
                        conn.execute("ROLLBACK")
                    raise
                conn.execute("COMMIT")
            finally:
                conn.close()

    # ── 메타 ──
    def schema_version(self) -> int:
        with self.read() as conn:
            return current_version(conn)

    def meta_get(self, key: str) -> str | None:
        with self.read() as conn:
            row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
            return row[0] if row else None

    def meta_set(self, key: str, value: str) -> None:
        with self.write() as conn:
            conn.execute("INSERT INTO meta(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                         (key, value))

    def table_counts(self) -> dict[str, int]:
        with self.read() as conn:
            return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in LEARNER_TABLES}

    def table_columns(self) -> dict[str, list[str]]:
        with self.read() as conn:
            return {t: [r["name"] for r in conn.execute(f"PRAGMA table_info({t})")] for t in LEARNER_TABLES}

    # ── 활동 기록 ──
    @staticmethod
    def _activity(conn: sqlite3.Connection, kind: str, target_id: str, detail: str, at: str) -> None:
        conn.execute("INSERT INTO activity_log(at, kind, target_id, detail) VALUES(?, ?, ?, ?)", (at, kind, target_id, detail))

    def activity_recent(self, limit: int = 20) -> list[dict]:
        with self.read() as conn:
            rows = conn.execute("SELECT * FROM activity_log ORDER BY at DESC, id DESC LIMIT ?", (limit,)).fetchall()
            return [dict(r) for r in rows]

    # ── 초안 ──
    def draft_get(self, exercise_id: str) -> dict | None:
        with self.read() as conn:
            row = conn.execute("SELECT files, updated_at FROM drafts WHERE exercise_id = ?", (exercise_id,)).fetchone()
        if not row:
            return None
        return {"files": _loads(row["files"]) or [], "updated_at": row["updated_at"]}

    @staticmethod
    def _draft_put(conn: sqlite3.Connection, exercise_id: str, files: list[dict], at: str) -> None:
        conn.execute("INSERT INTO drafts(exercise_id, files, updated_at) VALUES(?, ?, ?) "
                     "ON CONFLICT(exercise_id) DO UPDATE SET files = excluded.files, updated_at = excluded.updated_at",
                     (exercise_id, _dumps(files), at))

    def draft_put(self, exercise_id: str, files: list[dict]) -> str:
        at = utcnow()
        with self.write() as conn:
            self._draft_put(conn, exercise_id, files, at)
        return at

    def draft_delete(self, exercise_id: str) -> bool:
        with self.write() as conn:
            return conn.execute("DELETE FROM drafts WHERE exercise_id = ?", (exercise_id,)).rowcount > 0

    # ── 제출 ──
    def submission_add(self, *, exercise_id: str, unit_id: str | None, mode: str, status: str, score: int,
                       passed: int, total: int, counted: bool, files: list[dict] | None = None,
                       answers: dict | None = None, result: dict | None = None, quiz: dict | None = None,
                       save_draft: bool = False, activity_detail: str = "") -> dict:
        """제출 하나를 기록한다. 같은 트랜잭션에서 힌트·해설 열람 여부를 확정하고 초안도 갱신한다."""
        at = utcnow()
        with self.write() as conn:
            hints_used = conn.execute("SELECT COUNT(*) FROM hint_views WHERE exercise_id = ?", (exercise_id,)).fetchone()[0]
            solution_viewed = conn.execute("SELECT COUNT(*) FROM solution_views WHERE exercise_id = ?",
                                           (exercise_id,)).fetchone()[0] > 0
            prior_pass = conn.execute("SELECT COUNT(*) FROM submissions WHERE exercise_id = ? AND counted = 1 AND status = 'passed'",
                                      (exercise_id,)).fetchone()[0] > 0
            cur = conn.execute(
                "INSERT INTO submissions(exercise_id, unit_id, created_at, mode, files, answers, result, quiz, status, score, "
                "passed, total, counted, hints_used, solution_viewed) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (exercise_id, unit_id, at, mode, _dumps(files) if files is not None else None,
                 _dumps(answers) if answers is not None else None, _dumps(result) if result is not None else None,
                 _dumps(quiz) if quiz is not None else None, status, int(score), int(passed), int(total),
                 1 if counted else 0, hints_used, 1 if solution_viewed else 0))
            if save_draft and files is not None:
                self._draft_put(conn, exercise_id, files, at)
            self._activity(conn, "exercise", exercise_id, activity_detail or f"제출: {status}", at)
        return {"id": cur.lastrowid, "created_at": at, "hints_used": hints_used,
                "first_pass": counted and status == "passed" and not prior_pass}

    def submissions_list(self, exercise_id: str) -> list[dict]:
        with self.read() as conn:
            rows = conn.execute("SELECT id, created_at, status, score, passed, total FROM submissions "
                                "WHERE exercise_id = ? ORDER BY id DESC", (exercise_id,)).fetchall()
            return [dict(r) for r in rows]

    def submission_get(self, submission_id: int) -> dict | None:
        with self.read() as conn:
            row = conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        for key in ("files", "answers", "result", "quiz"):
            d[key] = _loads(d[key])
        return d

    # ── 힌트 ──
    def hint_levels(self, exercise_id: str) -> list[int]:
        with self.read() as conn:
            return [r[0] for r in conn.execute("SELECT level FROM hint_views WHERE exercise_id = ? ORDER BY level",
                                               (exercise_id,))]

    def hint_open(self, exercise_id: str, level: int) -> tuple[bool, list[int]]:
        """반환: (이번에 새로 열었는가, 연 단계 목록). 앞 단계가 열려 있지 않으면 (False, 목록)과 함께 ValueError."""
        at = utcnow()
        with self.write() as conn:
            opened = [r[0] for r in conn.execute("SELECT level FROM hint_views WHERE exercise_id = ? ORDER BY level",
                                                 (exercise_id,))]
            if level in opened:
                return False, opened
            missing = [lv for lv in range(1, level) if lv not in opened]
            if missing:
                raise HintOrderError(missing[0])
            conn.execute("INSERT INTO hint_views(exercise_id, level, opened_at) VALUES(?, ?, ?)", (exercise_id, level, at))
            self._activity(conn, "exercise", exercise_id, f"힌트 {level} 열람", at)
            return True, sorted(opened + [level])

    # ── 해설 ──
    def solution_unlock(self, exercise_id: str, before_pass: bool) -> None:
        at = utcnow()
        with self.write() as conn:
            cur = conn.execute("INSERT OR IGNORE INTO solution_views(exercise_id, unlocked_at, before_pass) VALUES(?, ?, ?)",
                               (exercise_id, at, 1 if before_pass else 0))
            if cur.rowcount:
                self._activity(conn, "exercise", exercise_id, "해설 열람 선택", at)

    # ── 강의 ──
    def lesson_get(self, lesson_id: str) -> dict | None:
        with self.read() as conn:
            row = conn.execute("SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)).fetchone()
            return dict(row) if row else None

    def lesson_view(self, lesson_id: str, unit_id: str) -> None:
        at = utcnow()
        with self.write() as conn:
            conn.execute("INSERT INTO lesson_progress(lesson_id, unit_id, first_viewed_at, last_viewed_at) VALUES(?, ?, ?, ?) "
                         "ON CONFLICT(lesson_id) DO UPDATE SET last_viewed_at = excluded.last_viewed_at",
                         (lesson_id, unit_id, at, at))

    def lesson_set_completed(self, lesson_id: str, unit_id: str, completed: bool) -> dict:
        at = utcnow()
        with self.write() as conn:
            row = conn.execute("SELECT completed, completed_at FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)).fetchone()
            if completed:
                completed_at = row["completed_at"] if row and row["completed"] else at
            else:
                completed_at = None
            conn.execute("INSERT INTO lesson_progress(lesson_id, unit_id, completed, completed_at, first_viewed_at, last_viewed_at) "
                         "VALUES(?, ?, ?, ?, ?, ?) ON CONFLICT(lesson_id) DO UPDATE SET completed = excluded.completed, "
                         "completed_at = excluded.completed_at",
                         (lesson_id, unit_id, 1 if completed else 0, completed_at, at, at))
            if bool(row and row["completed"]) != completed:
                self._activity(conn, "lesson", lesson_id, "완료" if completed else "완료 취소", at)
        return {"completed": completed, "completed_at": completed_at}

    # ── 평가 ──
    def attempt_add(self, *, assessment_id: str, kind: str, unit_id: str | None, answers: dict, score: int,
                    passed: int, total: int, result: dict) -> dict:
        at = utcnow()
        with self.write() as conn:
            cur = conn.execute(
                "INSERT INTO assessment_attempts(assessment_id, kind, unit_id, created_at, answers, score, passed, total, result) "
                "VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (assessment_id, kind, unit_id, at, _dumps(answers), int(score), int(passed), int(total), _dumps(result)))
            self._activity(conn, "assessment", assessment_id, f"응시: {score}점 ({passed}/{total})", at)
        return {"id": cur.lastrowid, "created_at": at}

    def attempt_latest(self, assessment_id: str) -> dict | None:
        with self.read() as conn:
            row = conn.execute("SELECT * FROM assessment_attempts WHERE assessment_id = ? ORDER BY id DESC LIMIT 1",
                               (assessment_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["answers"], d["result"] = _loads(d["answers"]), _loads(d["result"])
        return d

    # ── 루브릭 ──
    def rubric_get(self, exercise_id: str) -> set[str]:
        with self.read() as conn:
            return {r[0] for r in conn.execute("SELECT item_id FROM rubric_checks WHERE exercise_id = ?", (exercise_id,))}

    def rubric_set(self, exercise_id: str, item_ids: list[str]) -> None:
        at = utcnow()
        with self.write() as conn:
            existing = {r[0] for r in conn.execute("SELECT item_id FROM rubric_checks WHERE exercise_id = ?", (exercise_id,))}
            wanted = set(item_ids)
            for item in existing - wanted:
                conn.execute("DELETE FROM rubric_checks WHERE exercise_id = ? AND item_id = ?", (exercise_id, item))
            for item in sorted(wanted - existing):
                conn.execute("INSERT INTO rubric_checks(exercise_id, item_id, checked_at) VALUES(?, ?, ?)", (exercise_id, item, at))

    # ── 노트 ──
    def note_get(self, target_id: str) -> dict | None:
        with self.read() as conn:
            row = conn.execute("SELECT body, updated_at FROM notes WHERE target_id = ?", (target_id,)).fetchone()
            return dict(row) if row else None

    def note_put(self, target_id: str, body: str) -> str:
        at = utcnow()
        with self.write() as conn:
            conn.execute("INSERT INTO notes(target_id, body, updated_at) VALUES(?, ?, ?) "
                         "ON CONFLICT(target_id) DO UPDATE SET body = excluded.body, updated_at = excluded.updated_at",
                         (target_id, body, at))
        return at

    # ── 요약 ──
    def snapshot(self) -> LearnerSnapshot:
        snap = LearnerSnapshot()
        with self.read() as conn:
            for r in conn.execute("SELECT * FROM lesson_progress"):
                snap.lessons[r["lesson_id"]] = dict(r)
            for r in conn.execute(
                    "SELECT exercise_id, COUNT(*) AS attempts, MAX(score) AS best, MAX(status = 'passed') AS passed, "
                    "MAX(status = 'passed' AND hints_used = 0 AND solution_viewed = 0) AS independent, MAX(created_at) AS last_at "
                    "FROM submissions WHERE counted = 1 GROUP BY exercise_id"):
                snap.exercises[r["exercise_id"]] = ExerciseRecord(
                    attempts=r["attempts"], best_score=r["best"], passed=bool(r["passed"]),
                    independent=bool(r["independent"]), last_at=r["last_at"])
            snap.submitted = {r[0] for r in conn.execute("SELECT DISTINCT exercise_id FROM submissions")}
            snap.submissions_total = conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]
            for r in conn.execute("SELECT exercise_id, level FROM hint_views ORDER BY exercise_id, level"):
                snap.hints.setdefault(r["exercise_id"], []).append(r["level"])
            snap.hints_total = sum(len(v) for v in snap.hints.values())
            for r in conn.execute("SELECT * FROM solution_views"):
                snap.solutions[r["exercise_id"]] = dict(r)
            counts = {r["assessment_id"]: r["n"] for r in conn.execute(
                "SELECT assessment_id, COUNT(*) AS n FROM assessment_attempts GROUP BY assessment_id")}
            for r in conn.execute("SELECT * FROM assessment_attempts WHERE id IN "
                                  "(SELECT MAX(id) FROM assessment_attempts GROUP BY assessment_id)"):
                snap.assessments[r["assessment_id"]] = AssessmentRecord(
                    attempts=counts.get(r["assessment_id"], 0), last_score=r["score"], last_attempt_at=r["created_at"],
                    last_result=_loads(r["result"]), kind=r["kind"], unit_id=r["unit_id"])
            times = [conn.execute("SELECT MAX(at) FROM activity_log").fetchone()[0],
                     conn.execute("SELECT MAX(last_viewed_at) FROM lesson_progress").fetchone()[0],
                     conn.execute("SELECT MAX(updated_at) FROM drafts").fetchone()[0]]
            times = [t for t in times if t]
            snap.last_activity_at = max(times) if times else None
        return snap


class HintOrderError(ValueError):
    def __init__(self, missing_level: int):
        super().__init__(f"힌트 {missing_level}단계를 먼저 열어야 한다")
        self.missing_level = missing_level


__all__ = ["Store", "LearnerSnapshot", "ExerciseRecord", "AssessmentRecord", "HintOrderError", "utcnow",
           "SCHEMA_VERSION", "LEARNER_TABLES"]
