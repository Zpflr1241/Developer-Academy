"""학습자 데이터 백업·복원 (docs/API.md "백업과 복원").

백업 파일 형식
    {format: "devacademy-backup", schema_version, app_version, created_at,
     counts: {테이블: 행 수}, checksum, data: {테이블: [행, ...]}}

checksum은 data를 다음 규칙으로 정규화한 바이트의 SHA-256(16진수 소문자)이다.
    json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

복원은 형식·스키마 버전·체크섬·테이블과 열 이름을 모두 검증한 뒤, 현재 데이터를 안전 백업 파일로 저장하고
하나의 트랜잭션에서 모든 학습자 테이블을 비우고 다시 채운다. 어느 단계에서든 실패하면 기존 데이터가 그대로 남는다.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .db import Store, utcnow
from .migrations import LEARNER_TABLES, SCHEMA_VERSION, schema_columns

FORMAT = "devacademy-backup"
MIN_SCHEMA_VERSION = 1


class BackupError(ValueError):
    """백업 파일이 올바르지 않거나 복원할 수 없을 때."""


def canonical_bytes(data) -> bytes:
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def checksum(data) -> str:
    return hashlib.sha256(canonical_bytes(data)).hexdigest()


def export_backup(store: Store, app_version: str) -> dict:
    """현재 학습자 데이터 전체를 백업 문서로 만든다 (한 읽기 트랜잭션 안의 일관된 상태)."""
    data: dict[str, list[dict]] = {}
    with store.read() as conn:
        conn.execute("BEGIN")
        try:
            for table in LEARNER_TABLES:
                order = "rowid"
                rows = conn.execute(f"SELECT * FROM {table} ORDER BY {order}").fetchall()
                data[table] = [dict(r) for r in rows]
        finally:
            conn.execute("COMMIT")
    return {
        "format": FORMAT,
        "schema_version": SCHEMA_VERSION,
        "app_version": app_version,
        "created_at": utcnow(),
        "counts": {t: len(rows) for t, rows in data.items()},
        "checksum": checksum(data),
        "data": data,
    }


def backup_filename(prefix: str = "devacademy-backup") -> str:
    return f"{prefix}-{utcnow().replace('-', '').replace(':', '')}.json"


def write_backup_file(doc: dict, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)
    return path


def read_backup_file(path: Path) -> dict:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as e:
        raise BackupError(f"백업 파일을 읽을 수 없다: {e}") from e
    try:
        doc = json.loads(text)
    except json.JSONDecodeError as e:
        raise BackupError(f"백업 파일이 올바른 JSON이 아니다: {e}") from e
    return doc


def validate_backup(doc, columns: dict[str, list[str]] | None = None) -> dict[str, list[dict]]:
    """백업 문서를 검증하고 복원할 data를 돌려준다. columns(테이블별 열 이름)를 생략하면 현재 스키마 기준으로 검사한다."""
    if not isinstance(doc, dict):
        raise BackupError("백업 문서는 JSON 객체여야 한다")
    if doc.get("format") != FORMAT:
        raise BackupError(f"백업 형식이 아니다 (format은 {FORMAT!r}이어야 한다)")
    version = doc.get("schema_version")
    if not isinstance(version, int) or isinstance(version, bool):
        raise BackupError("schema_version이 정수가 아니다")
    if version > SCHEMA_VERSION:
        raise BackupError(f"백업의 스키마 버전({version})이 이 프로그램이 지원하는 버전({SCHEMA_VERSION})보다 높다. "
                          "프로그램을 먼저 갱신한다")
    if version < MIN_SCHEMA_VERSION:
        raise BackupError(f"지원하지 않는 스키마 버전: {version}")
    data = doc.get("data")
    if not isinstance(data, dict):
        raise BackupError("data가 객체가 아니다")
    expected = doc.get("checksum")
    if not isinstance(expected, str):
        raise BackupError("checksum이 없다")
    actual = checksum(data)
    if actual != expected.lower():
        raise BackupError("체크섬이 일치하지 않는다. 백업 파일이 손상되었거나 수정되었다")
    unknown = sorted(set(data) - set(LEARNER_TABLES))
    if unknown:
        raise BackupError(f"알 수 없는 테이블: {', '.join(unknown)}")
    counts = doc.get("counts")
    if counts is not None and not isinstance(counts, dict):
        raise BackupError("counts가 객체가 아니다")
    columns = columns or schema_columns()
    for table in LEARNER_TABLES:
        rows = data.get(table, [])
        if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
            raise BackupError(f"{table}: 행 목록 형식이 아니다")
        if counts is not None and table in counts and counts[table] != len(rows):
            raise BackupError(f"{table}: counts({counts[table]})와 실제 행 수({len(rows)})가 다르다")
        allowed = set(columns[table])
        for r in rows:
            for key, value in r.items():
                if key not in allowed:
                    raise BackupError(f"{table}: 알 수 없는 열 {key!r}")
                if value is not None and not isinstance(value, (str, int, float)):
                    raise BackupError(f"{table}.{key}: 값은 문자열·숫자·null이어야 한다")
    return {t: data.get(t, []) for t in LEARNER_TABLES}


def safety_backup_path(backups_dir: Path) -> Path:
    backups_dir = Path(backups_dir)
    base = backup_filename("pre-restore")
    path = backups_dir / base
    n = 1
    while path.exists():
        path = backups_dir / base.replace(".json", f"-{n}.json")
        n += 1
    return path


def restore_backup(store: Store, doc, backups_dir: Path, app_version: str) -> dict:
    """백업 문서로 학습자 데이터를 전부 대체한다. 반환: {restored, checksum_ok, safety_backup}."""
    columns = store.table_columns()
    data = validate_backup(doc, columns)
    safety = write_backup_file(export_backup(store, app_version), safety_backup_path(backups_dir))
    try:
        with store.write() as conn:
            for table in reversed(LEARNER_TABLES):
                conn.execute(f"DELETE FROM {table}")
            conn.execute("DELETE FROM sqlite_sequence")
            for table in LEARNER_TABLES:
                for row in data[table]:
                    keys = list(row)
                    if not keys:
                        raise BackupError(f"{table}: 빈 행")
                    sql = f"INSERT INTO {table}({', '.join(keys)}) VALUES({', '.join('?' for _ in keys)})"
                    conn.execute(sql, [row[k] for k in keys])
    except BackupError:
        raise
    except Exception as e:  # 제약 조건 위반 등. 트랜잭션은 이미 되돌려졌다
        raise BackupError(f"복원 중 오류가 나 되돌렸다: {e}") from e
    return {"restored": {t: len(data[t]) for t in LEARNER_TABLES}, "checksum_ok": True, "safety_backup": safety.name}
