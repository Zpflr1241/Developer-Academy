#!/usr/bin/env python
"""채점 샌드박스 준비: JUnit 실행기 jar를 내려받아 체크섬을 확인하고 Docker 이미지 두 개를 빌드한다.

    python scripts/build_runner_images.py            # jar 준비 + 이미지 빌드
    python scripts/build_runner_images.py --jar-only # jar만 준비 (local-unsafe 방식용)

버전과 체크섬은 platform/runner/lib/versions.json에 고정되어 있다. 네트워크는 이 스크립트를 실행할 때만 필요하다.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "platform" / "runner"
IMAGES = {"java": "devacademy-runner-java:17", "rust": "devacademy-runner-rust:1.96"}


def ensure_jars() -> None:
    versions = json.loads((RUNNER / "lib" / "versions.json").read_text(encoding="utf-8"))
    for name, item in versions.items():
        dest = RUNNER / "lib" / item["file"]
        if not dest.is_file() or hashlib.sha256(dest.read_bytes()).hexdigest() != item["sha256"]:
            print(f"내려받는 중: {name} {item['version']}")
            data = urllib.request.urlopen(item["url"], timeout=120).read()
            digest = hashlib.sha256(data).hexdigest()
            if digest != item["sha256"]:
                raise SystemExit(f"체크섬 불일치: {name} 기대 {item['sha256']}, 실제 {digest}")
            dest.write_bytes(data)
        print(f"확인: {name} {item['version']} sha256={item['sha256'][:16]}…")


def build_images() -> None:
    for lang, tag in IMAGES.items():
        print(f"빌드: {tag}")
        subprocess.run(["docker", "build", "-f", str(RUNNER / "images" / lang / "Dockerfile"), "-t", tag, str(RUNNER)], check=True)


def main() -> int:
    ensure_jars()
    if "--jar-only" not in sys.argv:
        build_images()
    return 0


if __name__ == "__main__":
    sys.exit(main())
