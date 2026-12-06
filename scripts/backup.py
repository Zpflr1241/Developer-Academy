"""학습자 데이터 백업·복원 명령행 도구 (서버 없이 SQLite에 직접 접근한다).

    python scripts/backup.py export --out <파일>      현재 학습자 데이터를 백업 파일로 저장
    python scripts/backup.py restore <파일>            백업으로 학습자 데이터를 전부 대체 (복원 전 자동 안전 백업)
    python scripts/backup.py verify <파일>             형식·스키마 버전·체크섬만 검사 (DB에 접근하지 않음)

공통 옵션: --data-dir <디렉터리> (기본: 환경 변수 DEVACADEMY_DATA_DIR 또는 <저장소>/data)
백업 파일 형식은 docs/API.md "백업과 복원"과 같다. 서버가 실행 중이어도 쓸 수 있다(SQLite 잠금으로 직렬화).
종료 코드: 0 성공, 1 검증·복원 실패, 2 사용법 오류.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parents[1] / "platform" / "server"
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from devacademy import __version__, config  # noqa: E402
from devacademy.store import Store  # noqa: E402
from devacademy.store import backup as B  # noqa: E402
from devacademy.store.migrations import SchemaVersionError  # noqa: E402


def _store(args) -> Store:
    data_dir = Path(args.data_dir).resolve() if args.data_dir else config.data_dir()
    return Store(data_dir / "learner.db")


def _counts(counts: dict) -> str:
    return ", ".join(f"{t} {n}" for t, n in counts.items())


def cmd_export(args) -> int:
    store = _store(args)
    doc = B.export_backup(store, __version__)
    path = B.write_backup_file(doc, Path(args.out))
    store.meta_set("last_export_at", doc["created_at"])
    print(f"백업 저장: {path}")
    print(f"  스키마 버전 {doc['schema_version']}, 체크섬 {doc['checksum'][:16]}…")
    print(f"  {_counts(doc['counts'])}")
    return 0


def cmd_restore(args) -> int:
    doc = B.read_backup_file(Path(args.file))
    store = _store(args)
    result = B.restore_backup(store, doc, store.path.parent / "backups", __version__)
    print(f"복원 완료: {_counts(result['restored'])}")
    print(f"  복원 전 데이터는 {store.path.parent / 'backups' / result['safety_backup']}에 저장했다")
    return 0


def cmd_verify(args) -> int:
    doc = B.read_backup_file(Path(args.file))
    data = B.validate_backup(doc)
    print(f"정상: 형식 {doc['format']}, 스키마 버전 {doc['schema_version']}, 생성 {doc.get('created_at', '?')}")
    print(f"  {_counts({t: len(rows) for t, rows in data.items()})}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Developer Academy 학습자 데이터 백업·복원")
    parser.add_argument("--data-dir", help="학습자 데이터 디렉터리 (learner.db가 있는 곳)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("export", help="백업 파일 만들기")
    p.add_argument("--out", required=True, help="저장할 백업 파일 경로")
    p.set_defaults(func=cmd_export)
    p = sub.add_parser("restore", help="백업 파일로 학습자 데이터를 전부 대체")
    p.add_argument("file")
    p.set_defaults(func=cmd_restore)
    p = sub.add_parser("verify", help="백업 파일의 형식과 체크섬 검사")
    p.add_argument("file")
    p.set_defaults(func=cmd_verify)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (B.BackupError, SchemaVersionError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
