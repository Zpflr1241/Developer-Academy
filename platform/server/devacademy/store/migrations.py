"""학습자 데이터베이스 스키마와 버전별 마이그레이션.

스키마 버전은 meta 테이블의 schema_version 키에 기록한다. MIGRATIONS[i]는 버전 i를 i+1로 올리는
SQL 문 목록이다. 새 변경은 기존 항목을 고치지 않고 목록 끝에 함수를 추가한다.
"""
from __future__ import annotations

import sqlite3

# 학습자 데이터 테이블 (백업·복원 대상, 복원 시 이 순서로 넣는다). meta는 포함하지 않는다.
LEARNER_TABLES: list[str] = [
    "drafts",
    "submissions",
    "hint_views",
    "solution_views",
    "lesson_progress",
    "assessment_attempts",
    "rubric_checks",
    "notes",
    "activity_log",
]

_V1 = [
    """CREATE TABLE drafts (
        exercise_id TEXT PRIMARY KEY,
        files TEXT NOT NULL,                 -- JSON: [{path, content}]
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exercise_id TEXT NOT NULL,
        unit_id TEXT,
        created_at TEXT NOT NULL,
        mode TEXT NOT NULL,                  -- stdio | unit_test | test_quality | quiz | rubric
        files TEXT,                          -- JSON: [{path, content}]
        answers TEXT,                        -- JSON: QuizAnswers
        result TEXT,                         -- JSON: 가림 규칙을 적용한 GradeResult
        quiz TEXT,                           -- JSON: 퀴즈 채점 결과
        status TEXT NOT NULL,                -- passed | failed | compile_error | timeout | internal_error
        score INTEGER NOT NULL DEFAULT 0,
        passed INTEGER NOT NULL DEFAULT 0,
        total INTEGER NOT NULL DEFAULT 0,
        counted INTEGER NOT NULL DEFAULT 1,  -- 0이면 통과 판정·시도 수에 반영하지 않는다 (internal_error)
        hints_used INTEGER NOT NULL DEFAULT 0,
        solution_viewed INTEGER NOT NULL DEFAULT 0
    )""",
    "CREATE INDEX ix_submissions_exercise ON submissions(exercise_id, id)",
    """CREATE TABLE hint_views (
        exercise_id TEXT NOT NULL,
        level INTEGER NOT NULL,
        opened_at TEXT NOT NULL,
        PRIMARY KEY (exercise_id, level)
    )""",
    """CREATE TABLE solution_views (
        exercise_id TEXT PRIMARY KEY,
        unlocked_at TEXT NOT NULL,
        before_pass INTEGER NOT NULL DEFAULT 1
    )""",
    """CREATE TABLE lesson_progress (
        lesson_id TEXT PRIMARY KEY,
        unit_id TEXT,
        completed INTEGER NOT NULL DEFAULT 0,
        completed_at TEXT,
        first_viewed_at TEXT,
        last_viewed_at TEXT
    )""",
    """CREATE TABLE assessment_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        assessment_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        unit_id TEXT,
        created_at TEXT NOT NULL,
        answers TEXT NOT NULL,               -- JSON
        score INTEGER NOT NULL,
        passed INTEGER NOT NULL,
        total INTEGER NOT NULL,
        result TEXT NOT NULL                 -- JSON: submit 응답 본문 (attempt_id·created_at 제외)
    )""",
    "CREATE INDEX ix_attempts_assessment ON assessment_attempts(assessment_id, id)",
    """CREATE TABLE rubric_checks (
        exercise_id TEXT NOT NULL,
        item_id TEXT NOT NULL,
        checked_at TEXT NOT NULL,
        PRIMARY KEY (exercise_id, item_id)
    )""",
    """CREATE TABLE notes (
        target_id TEXT PRIMARY KEY,
        body TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE activity_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        at TEXT NOT NULL,
        kind TEXT NOT NULL,                  -- lesson | exercise | assessment
        target_id TEXT NOT NULL,
        detail TEXT NOT NULL DEFAULT ''
    )""",
    "CREATE INDEX ix_activity_at ON activity_log(at, id)",
]

MIGRATIONS: list[list[str]] = [_V1]
SCHEMA_VERSION = len(MIGRATIONS)


class SchemaVersionError(RuntimeError):
    """데이터베이스가 이 프로그램보다 새로운 스키마 버전일 때."""


def current_version(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
    return int(row[0]) if row else 0


def schema_columns() -> dict[str, list[str]]:
    """현재 스키마의 학습자 테이블별 열 이름 (메모리 DB에 마이그레이션을 적용해 구한다)."""
    conn = sqlite3.connect(":memory:")
    try:
        migrate(conn)
        return {t: [r[1] for r in conn.execute(f"PRAGMA table_info({t})")] for t in LEARNER_TABLES}
    finally:
        conn.close()


def migrate(conn: sqlite3.Connection) -> int:
    """트랜잭션 안에서 호출한다. 반환: 마이그레이션 후 버전."""
    conn.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    version = current_version(conn)
    if version > SCHEMA_VERSION:
        raise SchemaVersionError(
            f"학습자 데이터베이스의 스키마 버전({version})이 이 프로그램이 지원하는 버전({SCHEMA_VERSION})보다 높다")
    for target in range(version, SCHEMA_VERSION):
        for stmt in MIGRATIONS[target]:
            conn.execute(stmt)
        conn.execute("INSERT INTO meta(key, value) VALUES('schema_version', ?) "
                     "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (str(target + 1),))
    return SCHEMA_VERSION
