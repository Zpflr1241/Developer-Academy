"""SQLite 저장소: 스키마 버전, 마이그레이션 구조, 트랜잭션 되돌리기, 스레드 동시 접근."""
from __future__ import annotations

import sqlite3
from concurrent.futures import ThreadPoolExecutor

import pytest

from devacademy.store import LEARNER_TABLES, SCHEMA_VERSION, Store
from devacademy.store import migrations as mig


def test_new_database_has_schema_and_version(tmp_path):
    store = Store(tmp_path / "learner.db")
    assert store.schema_version() == SCHEMA_VERSION == 1
    assert store.table_counts() == {t: 0 for t in LEARNER_TABLES}
    with store.read() as conn:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert set(LEARNER_TABLES) | {"meta"} <= tables
    # 다시 열어도 마이그레이션이 중복 적용되지 않는다
    Store(tmp_path / "learner.db").note_put("J01", "메모")
    assert Store(tmp_path / "learner.db").note_get("J01")["body"] == "메모"


def test_future_schema_version_is_refused(tmp_path):
    path = tmp_path / "learner.db"
    Store(path)
    conn = sqlite3.connect(path)
    conn.execute("UPDATE meta SET value = '99' WHERE key = 'schema_version'")
    conn.commit()
    conn.close()
    with pytest.raises(mig.SchemaVersionError):
        Store(path)


def test_migration_list_upgrades_existing_data(tmp_path, monkeypatch):
    path = tmp_path / "learner.db"
    Store(path).note_put("J01", "버전 1에서 쓴 메모")
    v2 = ["ALTER TABLE notes ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0"]
    monkeypatch.setattr(mig, "MIGRATIONS", mig.MIGRATIONS + [v2])
    monkeypatch.setattr(mig, "SCHEMA_VERSION", 2)
    store = Store(path)
    assert store.schema_version() == 2
    with store.read() as conn:
        row = dict(conn.execute("SELECT * FROM notes").fetchone())
    assert row["body"] == "버전 1에서 쓴 메모" and row["pinned"] == 0


def test_write_transaction_rolls_back_on_error(tmp_path):
    store = Store(tmp_path / "learner.db")
    with pytest.raises(RuntimeError):
        with store.write() as conn:
            conn.execute("INSERT INTO notes(target_id, body, updated_at) VALUES('J01', 'x', 't')")
            raise RuntimeError("중간 실패")
    assert store.note_get("J01") is None


def test_concurrent_access_from_threads(tmp_path):
    store = Store(tmp_path / "learner.db")

    def work(i: int) -> None:
        store.note_put(f"J{i % 10:02d}", f"메모 {i}")
        store.submission_add(exercise_id=f"J01-E{i % 5:02d}", unit_id="J01", mode="quiz", status="passed" if i % 2 else "failed",
                             score=100 if i % 2 else 0, passed=1, total=1, counted=True, answers={"Q1": "A"})
        store.draft_put(f"J01-E{i % 5:02d}", [{"path": "Main.java", "content": str(i)}])
        if i % 7 == 0:
            store.lesson_set_completed(f"J01-L{i % 3:02d}", "J01", True)
        snap = store.snapshot()
        assert snap.submissions_total >= 1

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(work, range(200)))
    counts = store.table_counts()
    assert counts["submissions"] == 200 and counts["notes"] == 10 and counts["drafts"] == 5
    snap = store.snapshot()
    assert all(rec.passed for rec in snap.exercises.values())
    assert sum(rec.attempts for rec in snap.exercises.values()) == 200


def test_hint_order_enforced_in_store(tmp_path):
    from devacademy.store.db import HintOrderError

    store = Store(tmp_path / "learner.db")
    with pytest.raises(HintOrderError):
        store.hint_open("J01-E01", 2)
    assert store.hint_open("J01-E01", 1) == (True, [1])
    assert store.hint_open("J01-E01", 1) == (False, [1])
    assert store.hint_open("J01-E01", 2) == (True, [1, 2])
    rec = store.submission_add(exercise_id="J01-E01", unit_id="J01", mode="quiz", status="passed", score=100, passed=1,
                               total=1, counted=True)
    assert rec["hints_used"] == 2 and rec["first_pass"] is True
    assert store.snapshot().exercise("J01-E01").independent is False
