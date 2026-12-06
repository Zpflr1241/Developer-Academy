#!/usr/bin/env python
"""교육 콘텐츠 정적 검증.

    python scripts/validate_content.py              # content/ 전체
    python scripts/validate_content.py --unit J04   # 단원 하나
    python scripts/validate_content.py --json

스키마, ID, 계획과의 일치, 필수 파일, 강의 본문 구성, 내부 링크, 선수 학습 그래프, 자리 표시자,
민감 정보를 검사한다. 오류가 있으면 종료 코드 1. 실행이 필요한 검증은
`python -m devacademy.runner.cli unit <단원>`을 쓴다.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "platform" / "server"))

from devacademy import config  # noqa: E402
from devacademy.content.validate import validate  # noqa: E402


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="교육 콘텐츠 정적 검증")
    ap.add_argument("--unit", help="단원 ID (예: J04)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--content-dir", default=None)
    args = ap.parse_args()
    root = Path(args.content_dir).resolve() if args.content_dir else config.content_dir()
    result = validate(root, args.unit)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for w in result["warnings"]:
            print(f"WARN  {w['path']}: {w['message']}")
        for e in result["errors"]:
            print(f"ERROR {e['path']}: {e['message']}")
        print(json.dumps(result["stats"], ensure_ascii=False))
        print("OK" if result["ok"] else f"FAILED ({len(result['errors'])} errors, {len(result['warnings'])} warnings)")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
