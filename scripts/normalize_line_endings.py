#!/usr/bin/env python
"""콘텐츠 텍스트 파일의 CRLF 줄바꿈을 LF로 바꾼다.

    python scripts/normalize_line_endings.py [경로 ...]   # 기본: content/

Windows 편집기가 만든 CRLF를 정리하는 도구다. 내용은 바꾸지 않는다.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = {".md", ".yaml", ".yml", ".java", ".rs", ".in", ".out", ".txt", ".json", ".toml"}


def main() -> int:
    targets = [Path(a) for a in sys.argv[1:]] or [ROOT / "content"]
    changed = 0
    for target in targets:
        files = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file())
        for p in files:
            if p.suffix.lower() not in TEXT:
                continue
            raw = p.read_bytes()
            if b"\r\n" in raw:
                p.write_bytes(raw.replace(b"\r\n", b"\n"))
                changed += 1
                print(f"LF로 변환: {p.relative_to(ROOT) if p.is_relative_to(ROOT) else p}")
    print(f"{changed}개 파일 변환")
    return 0


if __name__ == "__main__":
    sys.exit(main())
