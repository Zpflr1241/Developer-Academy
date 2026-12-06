"""백업·복원: API와 CLI 왕복, 손상된 백업 거부와 기존 데이터 보존."""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys

import pytest

from conftest import REPO_ROOT
from devacademy.store import LEARNER_TABLES, Store
from devacademy.store import backup as B

CLI = REPO_ROOT / "scripts" / "backup.py"
QUIZ_RIGHT = {"Q1": "A", "Q2": ["A", "C"], "Q3": "33"}


def populate(client) -> None:
    """모든 학습자 테이블에 행이 생기도록 API를 호출한다 (샌드박스 불필요)."""
    client.get("/api/lessons/J99-L02")
    assert client.post("/api/lessons/J99-L01/complete", json={"completed": True}).status_code == 200
    assert client.put("/api/exercises/J99-E01/draft", json={"files": [{"path": "Calc.java", "content": "// 한글 초안\n"}]}).status_code == 200
    assert client.post("/api/exercises/J99-E04/hints/1/open").status_code == 200
    assert client.post("/api/exercises/J99-E04/submit", json={"answers": {"Q1": "B"}}).status_code == 200
    assert client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT}).status_code == 200
    assert client.post("/api/exercises/J99-E02/solution/unlock", json={"confirm": True}).status_code == 200
    assert client.put("/api/exercises/J99-E05/rubric", json={"checked": ["naming"]}).status_code == 200
    assert client.post("/api/exercises/J99-E05/submit", json={"files": [{"path": "DESIGN.md", "content": "설계"}]}).status_code == 200
    assert client.put("/api/notes/J99", json={"body": "메모 \"따옴표\"와 줄바꿈\n둘째 줄"}).status_code == 200
    assert client.post("/api/assessments/DIAG-JAVA/submit", json={"answers": {"DIAG-JAVA-Q01": "A"}}).status_code == 200


def dump(store: Store) -> dict:
    with store.read() as conn:
        return {t: [dict(r) for r in conn.execute(f"SELECT * FROM {t} ORDER BY rowid")] for t in LEARNER_TABLES}


def wipe(store: Store) -> None:
    with store.write() as conn:
        for t in LEARNER_TABLES:
            conn.execute(f"DELETE FROM {t}")


def test_api_export_wipe_restore_roundtrip(client, state):
    populate(client)
    before = dump(state.store)
    assert all(before[t] for t in LEARNER_TABLES), {t: len(v) for t, v in before.items()}

    r = client.get("/api/backup/export")
    assert r.status_code == 200
    cd = r.headers["content-disposition"]
    assert cd.startswith('attachment; filename="devacademy-backup-') and cd.endswith('.json"')
    doc = r.json()
    assert doc["format"] == "devacademy-backup" and doc["schema_version"] == 1 and doc["app_version"] == "0.1.0"
    assert doc["counts"] == {t: len(before[t]) for t in LEARNER_TABLES}
    assert doc["checksum"] == B.checksum(doc["data"]) and len(doc["checksum"]) == 64
    status = client.get("/api/backup/status").json()
    assert status["last_export_at"] == doc["created_at"] and status["schema_version"] == 1
    assert status["db_path"].endswith("learner.db") and status["counts"] == doc["counts"]

    wipe(state.store)
    assert all(n == 0 for n in state.store.table_counts().values())

    r = client.post("/api/backup/restore", content=r.content, headers={"Content-Type": "application/json"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["checksum_ok"] is True and body["restored"] == doc["counts"]
    assert body["safety_backup"].startswith("pre-restore-") and body["safety_backup"].endswith(".json")
    safety = state.backups_dir / body["safety_backup"]
    assert safety.is_file()
    assert all(n == 0 for n in json.loads(safety.read_text(encoding="utf-8"))["counts"].values())   # 복원 직전(빈) 상태

    assert dump(state.store) == before
    # 복원 뒤에도 자동 증가 ID가 겹치지 않는다
    max_id = max(row["id"] for row in before["submissions"])
    new = client.post("/api/exercises/J99-E04/submit", json={"answers": QUIZ_RIGHT}).json()
    assert new["submission_id"] > max_id
    assert client.get("/api/exercises/J99-E04").json()["status"] == "passed"


def _recheck(doc: dict) -> dict:
    doc["checksum"] = B.checksum(doc["data"])
    return doc


def _corruptions(doc: dict) -> dict[str, bytes]:
    out = {}
    d = copy.deepcopy(doc)
    d["data"]["notes"][0]["body"] = "변조된 메모"
    out["checksum_mismatch"] = d
    d = copy.deepcopy(doc)
    d["format"] = "something-else"
    out["wrong_format"] = d
    d = copy.deepcopy(doc)
    d["schema_version"] = 99
    out["future_schema"] = d
    d = copy.deepcopy(doc)
    d["schema_version"] = "1"
    out["schema_not_int"] = d
    d = copy.deepcopy(doc)
    del d["data"]
    out["missing_data"] = d
    d = copy.deepcopy(doc)
    d["data"]["evil_table"] = []
    out["unknown_table"] = _recheck(d)
    d = copy.deepcopy(doc)
    d["data"]["notes"][0]["body; DROP TABLE notes; --"] = "x"
    out["unknown_column"] = _recheck(d)
    d = copy.deepcopy(doc)
    d["data"]["notes"].append(dict(d["data"]["notes"][0]))      # 기본 키 중복: 삽입 도중 실패
    d["counts"]["notes"] += 1
    out["constraint_violation"] = _recheck(d)
    d = copy.deepcopy(doc)
    d["counts"]["drafts"] = 42
    out["count_mismatch"] = d
    d = copy.deepcopy(doc)
    d["data"]["drafts"][0]["files"] = {"nested": "object"}
    out["bad_value_type"] = _recheck(d)
    encoded = {k: json.dumps(v, ensure_ascii=False).encode("utf-8") for k, v in out.items()}
    encoded["not_json"] = b'{"format": "devacademy-backup", '
    encoded["json_array"] = b"[]"
    return encoded


def test_corrupted_backups_are_rejected_and_data_kept(client, state):
    populate(client)
    doc = client.get("/api/backup/export").json()
    client.put("/api/notes/J99-L01", json={"body": "내보내기 이후 데이터"})
    before = dump(state.store)
    for name, payload in _corruptions(doc).items():
        r = client.post("/api/backup/restore", content=payload, headers={"Content-Type": "application/json"})
        assert r.status_code == 400, (name, r.text)
        assert r.json()["detail"]["code"] == "bad_request", name
        assert dump(state.store) == before, f"{name}: 기존 데이터가 바뀌었다"
    # 검증 단계에서 거부된 경우에는 안전 백업도 만들지 않는다 (제약 위반만 검증 뒤 단계에서 실패)
    safety = list(state.backups_dir.glob("pre-restore-*.json")) if state.backups_dir.exists() else []
    assert len(safety) == 1


def test_future_schema_message(client):
    doc = client.get("/api/backup/export").json()
    doc["schema_version"] = 2
    r = client.post("/api/backup/restore", json=doc)
    assert r.status_code == 400 and "스키마 버전" in r.json()["detail"]["message"]


# ───────────────────────── CLI ─────────────────────────

def run_cli(*args: str, data_dir=None) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    cmd = [sys.executable, str(CLI)] + (["--data-dir", str(data_dir)] if data_dir else []) + list(args)
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env, timeout=120)


def test_cli_export_verify_restore_roundtrip(client, state, tmp_path):
    populate(client)
    before = dump(state.store)
    out = tmp_path / "out" / "backup.json"
    p = run_cli("export", "--out", str(out), data_dir=state.data_dir)
    assert p.returncode == 0, p.stderr
    assert out.is_file()
    p = run_cli("verify", str(out))
    assert p.returncode == 0 and "정상" in p.stdout, p.stderr
    wipe(state.store)
    p = run_cli("restore", str(out), data_dir=state.data_dir)
    assert p.returncode == 0, p.stderr
    assert dump(state.store) == before
    assert list((state.data_dir / "backups").glob("pre-restore-*.json"))
    # API가 만든 백업 파일도 같은 형식이다
    api_file = tmp_path / "api.json"
    api_file.write_bytes(client.get("/api/backup/export").content)
    assert run_cli("verify", str(api_file)).returncode == 0


def test_cli_rejects_corrupted_files(client, state, tmp_path):
    populate(client)
    doc = client.get("/api/backup/export").json()
    before = dump(state.store)
    for name, payload in _corruptions(doc).items():
        f = tmp_path / f"{name}.json"
        f.write_bytes(payload)
        if name != "constraint_violation":
            p = run_cli("verify", str(f))
            assert p.returncode == 1 and "오류" in p.stderr, (name, p.stdout, p.stderr)
    for name in ("checksum_mismatch", "future_schema", "constraint_violation", "not_json"):
        p = run_cli("restore", str(tmp_path / f"{name}.json"), data_dir=state.data_dir)
        assert p.returncode == 1, (name, p.stdout, p.stderr)
        assert dump(state.store) == before
    assert run_cli("verify", str(tmp_path / "missing.json")).returncode == 1
    assert run_cli("bogus").returncode == 2


@pytest.mark.parametrize("value", [1.5, None, "문자열", 7])
def test_checksum_canonical_form(value):
    data = {"notes": [{"b": value, "a": "한글"}]}
    expected = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    import hashlib

    assert B.checksum(data) == hashlib.sha256(expected).hexdigest()
    assert B.checksum({"notes": [{"a": "한글", "b": value}]}) == B.checksum(data)
